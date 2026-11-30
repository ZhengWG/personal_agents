"""Regression tests for post-training papers and published model weights."""

import pathlib
import sys
import unittest
from unittest import mock
from xml.etree import ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from pipeline import fetch


class ModelReleaseTests(unittest.TestCase):
    def test_keeps_recent_weight_repos_with_license_and_access_metadata(self):
        recent = "2026-11-28T08:00:00.000Z"
        weights = [{"rfilename": "model-00001-of-00002.safetensors"}]
        listings = [
            {
                "id": "publisher/Reasoning-Model",
                "createdAt": recent,
                "siblings": weights,
                "tags": ["text-generation", "license:apache-2.0"],
                "gated": "manual",
                "pipeline_tag": "text-generation",
                "likes": 0,
                "downloads": 7,
            },
            {
                "modelId": "publisher/Small-Model",
                "createdAt": "2026-11-27T00:00:00.000Z",
                "siblings": [{"rfilename": "gguf/Small-Model-Q4_K_M.gguf"}],
                "gated": False,
            },
            {
                "id": "publisher/Announcement",
                "createdAt": recent,
                "siblings": [
                    {"rfilename": "README.md"},
                    {"rfilename": "model.safetensors.index.json"},
                ],
            },
            {
                "id": "publisher/Private",
                "createdAt": recent,
                "private": True,
                "siblings": weights,
            },
            {
                "id": "publisher/Old",
                "createdAt": "2026-11-26T23:59:59.000Z",
                "siblings": weights,
            },
            {"id": "publisher/Undated", "siblings": weights},
            {"createdAt": recent, "siblings": weights},
        ]
        with mock.patch.object(fetch, "http_json", return_value=listings) as http_json:
            models = fetch.fetch_hf_models(["publisher"], "2026-11-27")

        self.assertIn("full=true", http_json.call_args.args[0])
        self.assertEqual({m["id"] for m in models}, {
            "hfmodel:publisher/Reasoning-Model", "hfmodel:publisher/Small-Model",
        })
        model = next(m for m in models if m["repo"] == "publisher/Reasoning-Model")
        self.assertEqual(model["url"], "https://huggingface.co/publisher/Reasoning-Model")
        self.assertEqual(model["license"], "apache-2.0")
        self.assertEqual(model["gated"], "manual")
        self.assertEqual(model["pipeline_tag"], "text-generation")
        self.assertEqual(
            (model["likes"], model["downloads"], model["created"]), (0, 7, "2026-11-28")
        )

    def test_one_failed_publisher_does_not_skip_the_next(self):
        model = {
            "id": "publisher/Legacy-Model",
            "createdAt": "2026-11-28T08:00:00.000Z",
            "siblings": [{"rfilename": "pytorch_model.bin"}],
        }
        with mock.patch.object(fetch, "http_json", side_effect=[OSError("unavailable"), [model]]):
            with mock.patch.object(fetch, "warn") as warn:
                models = fetch.fetch_hf_models(["unavailable", "publisher"], "2026-11-27")

        self.assertEqual([m["id"] for m in models], ["hfmodel:publisher/Legacy-Model"])
        warn.assert_called_once()


class ArxivScopeTests(unittest.TestCase):
    def test_keeps_language_model_rl_and_existing_inference_papers(self):
        papers = [
            (
                "2611.36000", "Stable GRPO with Verifiable Rewards",
                "We study post-training for large language models.",
            ),
            (
                "2611.36001", "Reinforcement Learning for LLMs",
                "We study how to assign credit across reasoning steps.",
            ),
            ("2611.36002", "Shared KV Cache for Inference", "We measure memory usage."),
            (
                "2611.36003", "Reinforcement Learning for Legged Robots",
                "We study reward design for motor control.",
            ),
            (
                "2611.36004", "A Corpus for Language Models",
                "We collect multilingual document samples.",
            ),
        ]
        feed = ET.Element("feed", xmlns="http://www.w3.org/2005/Atom")
        for paper_id, title, summary in papers:
            entry = ET.SubElement(feed, "entry")
            ET.SubElement(entry, "id").text = f"https://arxiv.org/abs/{paper_id}v1"
            ET.SubElement(entry, "published").text = "2026-11-28T08:00:00Z"
            ET.SubElement(entry, "title").text = title
            ET.SubElement(entry, "summary").text = summary

        with mock.patch.object(fetch, "http_get", return_value=ET.tostring(feed)):
            result = fetch.fetch_arxiv("2026-11-27")

        self.assertEqual([paper["id"] for paper in result], [
            "arxiv:2611.36000", "arxiv:2611.36001", "arxiv:2611.36002",
        ])


if __name__ == "__main__":
    unittest.main()
