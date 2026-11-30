#!/bin/zsh
# daily-ai-infra 的唯一入口 —— launchd 和手工都走这里。
#
#   ai-infra-agent/run.sh                   每日日报（launchd 调的就是这条）
#   ai-infra-agent/run.sh --since 6mo       主题趋势回顾报告
#
# 降级策略（分四级，永远不空手而归）：
#   L1  Agent 正常跑完                    → 完整日报，Agent 自己发信
#   L2  异常退出但报告已填过内容            → 加「未完成」横幅补发
#   L3  连报告都没有，但抓取结果在          → agent.py fallback 生成原始条目报告发出
#   L4  什么都没有                         → 才发失败告警
set -uo pipefail

# 共享底座：PATH / 代理 / 证书 / proxy_ok / run_agent；同时设好 $REPO
source "${0:A:h:h}/scripts/_env.sh"
if (( ! ${@[(Ie)--since]} )); then
  AGENT_CODEX_DEFAULT_MODEL=gpt-6.2-astra
  AGENT_CODEX_DEFAULT_EFFORT=xhigh
fi
configure_agent "$@" || exit $?
set -- "${AGENT_ARGS[@]}"
cd "$REPO" || exit 1

AGENT_DIR="${0:A:h}"
AGENT="$AGENT_DIR/agent.py"
PY=/usr/bin/python3

SINCE=""
[ "${1:-}" = "--since" ] && SINCE="${2:-}"

LOG_DIR="$REPO/logs"; mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/daily-ai-infra-$(date +%Y%m%d-%H%M%S).log"

RUN_START=$(date +%s)          # 判断产物是不是"本轮"生成的
TODAY=$(date +%Y-%m-%d)
FETCH_JSON="/tmp/ai-infra-$(date +%Y%m%d).json"
DISCOVER_JSON="/tmp/ai-infra-discover-$(date +%Y%m%d).json"

if [ -n "$SINCE" ]; then
  REPORT="$AGENT_DIR/reports/range-${SINCE}-to-${TODAY}.md"
  PROMPT="Follow .agents/skills/daily-ai-infra/SKILL.md in range mode. Run ai-infra-agent/agent.py fetch --mode range --since ${SINCE}. Write a thematic review covering ${SINCE} through ${TODAY}, grouped by theme around releases instead of listing PRs. Save it to ${REPORT}, then email it with scripts/send_mail.py."
  WATCHDOG=2400
else
  REPORT="$AGENT_DIR/reports/${TODAY}.md"
  PROMPT="Follow .agents/skills/daily-ai-infra/SKILL.md to produce today's (${TODAY}) daily brief. Save it to ${REPORT}, then email it with scripts/send_mail.py. Report the estimated reading time, item counts by category, and email delivery result."
  # 原 Claude 驱动在 2026-10-16 实测整轮 26 分 44 秒，1800 的余量只剩 4 分钟。
  # 被 kill 的代价是走降级：L2 补发半成品、或 L3 退回原始条目报告 —— 日报质量直接掉档，
  # 所以宁可把余量留足。抓取只占前 3 分钟（09:00:04 起、09:03 就落了 fetch json），
  # 切换 Agent 后按新日志复核，先保留已有预算。
  WATCHDOG=2700
fi

# --- 工具函数 ---
alert() {
  local reason="$1"
  echo "!!! daily-ai-infra FAILED: ${reason}"
  /usr/bin/osascript -e "display notification \"${reason}\" with title \"AI Infra Daily 失败\"" 2>/dev/null || true
  local f="${LOG_DIR}/.fail-${TODAY}.md"
  printf '⚠️ AI Infra Daily 失败 — %s\n\n原因：%s\n\n日志：%s\n' "$TODAY" "$reason" "$LOG_FILE" > "$f"
  $PY "${REPO}/scripts/send_mail.py" "$f" 2>/dev/null || true
}

notify() { /usr/bin/osascript -e "display notification \"$1\" with title \"AI Infra Daily 降级\"" 2>/dev/null || true; }

# 产物新鲜度：非空 **且** 本轮生成。少了后半句，上一轮留在磁盘的旧报告
# 会被误判成"本轮半成品"，重发旧内容 + 提交没报道过的条目。2026-08-07 真发生过。
fresh() {
  local f="$1" mt
  [ -s "$f" ] || return 1
  mt=$(stat -f %m "$f" 2>/dev/null || echo 0)
  [ "$mt" -ge "$RUN_START" ]
}

# 新日报先写要点，一条带证据的结果也可以补发。旧版沿用条目数判断。
report_usable() {
  fresh "$REPORT" || return 1
  if grep -qE '^(#{1,3}[[:space:]]+)?⚡[[:space:]]+今日要点' "$REPORT"; then
    grep -qE '^(● |[0-9]+\) ).*\]\(https?://' "$REPORT" && $PY "$AGENT" stats "$REPORT" >/dev/null
    return $?
  fi
  # grep -c 计数为 0 时「输出 0 且退出码非零」，不能写 `|| echo 0`（会得到 "0\n0"）
  local filled
  filled=$(grep -cE '^● |^[0-9]+\) ' "$REPORT" 2>/dev/null) || filled=0
  [ "${filled:-0}" -ge 5 ]
}

# 两阶段提交的第二阶段：报告确实送达之后，才把 pending 并进 seen.json
commit_dedup() { $PY "$AGENT" dedup --commit 2>&1 || true; }

{
  echo "=== daily-ai-infra START $(date -Iseconds) ${SINCE:+(range since $SINCE)} ==="

  if ! proxy_ok; then
    alert "代理 127.0.0.1:${PROXY_PORT} 不可达（Clash 没起？）"
    echo "=== daily-ai-infra END (preflight failed) $(date -Iseconds) ==="
    exit 1
  fi

  run_agent "$WATCHDOG" "$PROMPT"
  rc=$?
  echo "Exit code: ${rc}"

  # range 模式不做降级（回顾报告没有"半成品也值得发"的诉求）
  if [ -n "$SINCE" ]; then
    [ "$rc" -ne 0 ] && alert "range 报告失败（rc=${rc}）"

  elif [ "$rc" -eq 0 ] && report_usable; then
    echo "L1 正常完成（邮件由 ${AGENT_DRIVER} 自己发出）"
    # BEGIN AI INFRA WEBSITE SYNC
    if ! /Library/Developer/CommandLineTools/usr/bin/python3 /Users/zheng/Projects/personal_tools/ZhengWG.github.io/tools/ai_infra/sync_reports.py --agent-dir /Users/zheng/Projects/personal_tools/personal_agents/ai-infra-agent --state-dir /Users/zheng/.cache/ai-infra-website-sync --remote git@github.com:ZhengWG/ZhengWG.github.io.git --branch master --report-date "$TODAY"; then
      echo "AI Infra website sync FAILED; rerun sync_reports.py to retry."
    fi
    # END AI INFRA WEBSITE SYNC

  elif report_usable; then
    echo "L2 降级：报告已填过内容但 ${AGENT_DRIVER} 异常退出 (rc=${rc})，补发"
    local_tmp="${REPORT}.tmp"
    { head -1 "$REPORT"; echo ""
      echo "📌 ⚠️ 本期为**未完成报告**"
      echo "${AGENT_DRIVER} 在生成过程中被中断（退出码 ${rc}）。以下是中断前已生成的部分，后面的分类可能缺失。"
      echo "抓取到的原始数据仍在 ${FETCH_JSON}，下一轮会正常恢复。"; echo ""
      tail -n +2 "$REPORT"; } > "$local_tmp" && mv "$local_tmp" "$REPORT"
    if $PY "${REPO}/scripts/send_mail.py" "$REPORT"; then
      commit_dedup; notify "已补发未完成报告"
    else
      alert "半成品报告补发失败（rc=${rc}）"
    fi

  elif fresh "$FETCH_JSON"; then
    echo "L3 降级：无可用报告，用 ${FETCH_JSON} 生成原始条目报告"
    # 可选参数必须用数组传：zsh 默认不对变量展开做单词分割，写成
    # ${DISCOVER_JSON:+--discover "$DISCOVER_JSON"} 会塞给 argparse 一个
    # 带空格的单参数「--discover /tmp/x.json」，报 unrecognized arguments。
    # 2026-10-13 降级首次真被触发时就栽在这里，日报没发出去。
    discover_args=()
    [ -n "$DISCOVER_JSON" ] && [ -s "$DISCOVER_JSON" ] && discover_args=(--discover "$DISCOVER_JSON")
    if $PY "$AGENT" fallback --from "$FETCH_JSON" "${discover_args[@]}" \
         --reason "${AGENT_DRIVER} 在总结阶段被中断（退出码 ${rc}）" --out "$REPORT"; then
      if $PY "${REPO}/scripts/send_mail.py" "$REPORT"; then
        commit_dedup; notify "已发降级报告（原始条目）"
      else
        alert "降级报告生成成功但发信失败（rc=${rc}）"
      fi
    else
      alert "${AGENT_DRIVER} 退出码 ${rc}，且降级报告也生成失败"
    fi

  else
    alert "${AGENT_DRIVER} 退出码 ${rc}，且没有任何可用产物（连抓取结果都没有）"
  fi

  echo "=== daily-ai-infra END $(date -Iseconds) ==="
} >> "$LOG_FILE" 2>&1
