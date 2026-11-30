# 共享运行环境 —— 被各 agent 的 run.sh source（daily 和 --since range 两种模式都走它）。
#
# 为什么不 `source ~/.zshrc`：那是交互式 zshrc（oh-my-zsh 等），在非交互 shell 下会中途
# 中断，导致后面的 PATH / 代理没设上。所以显式自包含。
#
# 本文件只设环境、不执行业务逻辑，也不 set -e（由调用方决定）。

# 仓库根 = 本文件所在目录的上一级。zsh 里 source 时 $0 就是被 source 的文件路径。
REPO="${0:A:h:h}"

# --- Agent CLI ---
export PATH="$HOME/.local/bin:$PATH"

# --- node（npm 全局包要用；当前没有 agent 依赖它，留着给以后加的 agent）---
# 本机可能用 nvm 也可能用 Homebrew，按存在与否探测，不假设某一种。
# 注意 launchd/cron 的默认 PATH 只有 /bin:/usr/bin:/usr/ucb:/usr/local/bin，
# 不含 /opt/homebrew/bin —— 不显式加就是 command not found。
if [ -d "$HOME/.nvm/versions/node" ]; then
  export PATH="$HOME/.nvm/versions/node/$(ls "$HOME/.nvm/versions/node" | sort -V | tail -1)/bin:$PATH"
fi
for _d in /opt/homebrew/bin /usr/local/bin; do
  [ -x "$_d/node" ] && export PATH="$_d:$PATH"
done
unset _d

# --- ossutil（vllm-rebase 的 OSS 镜像同步要用）---
# 它装在 /usr/local/bin，而 launchd 给的 PATH 实测只有
#   /usr/bin:/bin:/usr/sbin:/sbin
# —— 没有 /usr/local/bin。上面那段 node 探测是「有 node 才加该目录」，node 在
# homebrew，所以 /usr/local/bin 一直没被加进来。少这一段，agent.py mirror 每轮
# 都以 FileNotFoundError: 'ossutil' 失败：2026-10-23 起连续三轮一个包都没传成，
# 而 CI 那边只报「OSS 镜像缺包」，两边对不上，拖到 10-26 才查出来。
for _d in /usr/local/bin /opt/homebrew/bin; do
  [ -x "$_d/ossutil" ] && export PATH="$_d:$PATH" && break
done
unset _d

# --- Ruff (rebase verification must work under launchd's minimal PATH) ---
for _d in "$HOME/.local/bin" /opt/homebrew/bin /usr/local/bin \
          "$HOME/miniforge3/bin" /opt/homebrew/Caskroom/miniforge/base/bin; do
  [ -x "$_d/ruff" ] && export PATH="$_d:$PATH" && break
done
unset _d

# --- 代理 ---
# 定时任务沿用本地 Clash 访问外网。交互式 shell 里并没有设这些变量，
# 所以这里是唯一来源，不是"补一份"。
PROXY_PORT="${PROXY_PORT:-7897}"
export HTTPS_PROXY="${HTTPS_PROXY:-http://127.0.0.1:${PROXY_PORT}}"
export HTTP_PROXY="${HTTP_PROXY:-http://127.0.0.1:${PROXY_PORT}}"
export ALL_PROXY="${ALL_PROXY:-socks5://127.0.0.1:${PROXY_PORT}}"
# 内网域名不走代理。当前没有 agent 访问内网，这几条是给以后留的，无害。
export NO_PROXY="localhost,127.0.0.1,*.alipay.com,*.antfin.com,*.alibaba-inc.com,*.aliyun-inc.com,*.taobao.com"

# --- 公司网络的 TLS 拦截 ---
# 装了 starpoint CertManager 的公司机器上，node 必须信任公司根证书，否则
# SSL certificate verification failed。没装的机器（本机就是）走不到这行，属正常。
CORP_CA="/Library/Application Support/starpoint/CertManager/certificate.crt"
[ -f "$CORP_CA" ] && export NODE_EXTRA_CA_CERTS="${NODE_EXTRA_CA_CERTS:-$CORP_CA}"

# --- GitHub token（可选，所有 agent 共用）---
# 有了它 API 额度从每小时 60 次变成 5000 次。只放不勾任何权限的 fine-grained token。
# 用之前先试一次：坏 token 比没有还糟 —— 每个请求都 401/403，而未认证至少能读公开仓库。
# 实际撞上过：vllm-project 和 sgl-project（LMSYS）都拒绝有效期超过 366 天的 fine-grained token，
# 而 token 一年内必然过期，过期那天不能让三个 agent 一起挂。
GITHUB_ENV_FILE="$HOME/.config/personal-agents/github.env"
if [ -f "$GITHUB_ENV_FILE" ]; then
  set -a; source "$GITHUB_ENV_FILE"; set +a
  _gh_code=$(curl -sS -m 15 -o /dev/null -w '%{http_code}' \
    -H "Authorization: Bearer ${GITHUB_TOKEN:-}" https://api.github.com/repos/vllm-project/vllm 2>/dev/null)
  if [ "$_gh_code" != "200" ]; then
    echo "[_env] GITHUB_TOKEN 不可用（HTTP ${_gh_code:-?}：过期，或有效期超过 366 天被组织拒绝），本轮按未认证跑" >&2
    unset GITHUB_TOKEN
  fi
  unset _gh_code
fi

# --- 代理预检 ---
# 返回 0 = 通。调用方自己决定失败时怎么告警（发邮件 / 弹通知 / 直接退出）。
proxy_ok() { nc -z -G3 127.0.0.1 "$PROXY_PORT" 2>/dev/null; }

# CLI flags > environment > local runner.env > driver defaults.
configure_agent() {
  local key default_model="" default_effort="high"
  local -A overrides
  for key in AGENT_DRIVER AGENT_MODEL AGENT_EFFORT; do
    if (( ${+parameters[$key]} )); then overrides[$key]="${(P)key}"; fi
  done
  local config_file="${AGENT_CONFIG_FILE:-$HOME/.config/personal-agents/runner.env}"
  if [ -f "$config_file" ]; then source "$config_file" || return; fi
  for key in "${(@k)overrides}"; do export "$key=${overrides[$key]}"; done

  AGENT_ARGS=()
  while [ $# -gt 0 ]; do
    case "$1" in
      --driver|--model|--effort)
        if [ $# -lt 2 ] || [ -z "$2" ] || [[ "$2" == --* ]]; then
          echo "Missing value for $1" >&2; return 2
        fi
        case "$1" in
          --driver) AGENT_DRIVER="$2" ;;
          --model) AGENT_MODEL="$2" ;;
          --effort) AGENT_EFFORT="$2" ;;
        esac
        shift 2 ;;
      --) AGENT_ARGS+=("$@"); break ;;
      *) AGENT_ARGS+=("$1"); shift ;;
    esac
  done
  AGENT_DRIVER="${AGENT_DRIVER:-codex}"
  case "$AGENT_DRIVER" in
    codex)
      default_model="${AGENT_CODEX_DEFAULT_MODEL:-gpt-6.1-sol}"
      default_effort="${AGENT_CODEX_DEFAULT_EFFORT:-high}"
      ;;
    claude) ;;
    *) echo "Unsupported driver: $AGENT_DRIVER (expected codex or claude)" >&2; return 2 ;;
  esac
  AGENT_MODEL="${AGENT_MODEL:-$default_model}"
  AGENT_EFFORT="${AGENT_EFFORT:-$default_effort}"
  case "$AGENT_EFFORT" in
    low|medium|high|xhigh|max) ;;
    *) echo "Unsupported effort: $AGENT_EFFORT" >&2; return 2 ;;
  esac
}

# Keep the watchdog independent of the selected CLI.
AGENT_RETRYABLE='ECONNRESET|ETIMEDOUT|EPIPE|socket hang up|Unable to connect to API|fetch failed|network error|stream disconnected|error sending request|connection reset'

run_agent() {
  local secs="$1" prompt="$2" out rc attempt
  local -a cli_args
  command -v "$AGENT_DRIVER" >/dev/null 2>&1 || { echo "[run_agent] $AGENT_DRIVER CLI not found" >&2; return 127; }
  prompt="Read AGENTS.md and follow the task skill. Write reports and final summaries in Chinese; use English for terminal commands and prompts. ${prompt}"
  case "$AGENT_DRIVER" in
    codex)
      cli_args=(codex --ask-for-approval never --search exec --sandbox danger-full-access
        --model "$AGENT_MODEL" --config "model_reasoning_effort=\"${AGENT_EFFORT}\""
        --cd "$REPO" --color never "$prompt") ;;
    claude)
      cli_args=(claude --print --dangerously-skip-permissions --effort "$AGENT_EFFORT")
      [ -n "$AGENT_MODEL" ] && cli_args+=(--model "$AGENT_MODEL")
      cli_args+=(-p "$prompt") ;;
    *) echo "Unsupported driver: $AGENT_DRIVER" >&2; return 2 ;;
  esac
  echo "[run_agent] driver=$AGENT_DRIVER model=${AGENT_MODEL:-CLI-default} effort=$AGENT_EFFORT"
  out="$(mktemp -t runagent)" || return 1
  for attempt in 1 2; do
    (cd "$REPO" && exec "${cli_args[@]}") </dev/null > "$out" 2>&1 &
    local cp=$!
    # && prevents cancellation of sleep from killing a completed CLI.
    ( sleep "$secs" && kill -9 "$cp" 2>/dev/null ) &
    local wd=$!
    wait "$cp"; rc=$?
    # Kill sleep first so it cannot be orphaned when the watchdog is cancelled.
    pkill -P "$wd" 2>/dev/null
    kill "$wd" 2>/dev/null
    cat "$out"
    [ "$rc" -eq 0 ] && break
    if [ "$attempt" -eq 1 ] && [ "$rc" -lt 128 ] && grep -qiE "$AGENT_RETRYABLE" "$out"; then
      echo "[run_agent] Transient network error (rc=$rc); retrying once in 60 seconds"
      sleep 60
      continue
    fi
    break
  done
  rm -f "$out"
  return $rc
}
