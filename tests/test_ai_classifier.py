import pytest
import json
from pathlib import Path
from unittest.mock import MagicMock, patch
from ai_classifier import classify_files, ClassifyResult


MOCK_RESPONSE = {
    "app_categories": {
        "游戏": ["炉石传说.lnk"],
        "工作工具": ["Cursor.lnk"],
        "社交通讯": [],
        "系统工具": [],
        "其他应用": [],
    },
    "project_files": {
        "ROK": ["GCC六国源数据.xlsx"],
        "个人文件": ["微信图片_xxx.jpg"],
        "临时未分类": ["新建文本文件.txt"],
    },
}


def _make_mock_client(response_text: str):
    mock_message = MagicMock()
    mock_message.content = response_text
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response
    return mock_client


def test_classify_returns_correct_structure(tmp_path):
    shortcuts = [Path("炉石传说.lnk"), Path("Cursor.lnk")]
    files = [Path("GCC六国源数据.xlsx"), Path("微信图片_xxx.jpg"), Path("新建文本文件.txt")]

    with patch("ai_classifier.OpenAI", return_value=_make_mock_client(json.dumps(MOCK_RESPONSE, ensure_ascii=False))):
        result = classify_files(
            shortcuts=shortcuts,
            files=files,
            project_keywords={"ROK": ["ROK", "GCC"]},
            app_categories={"游戏": ["炉石传说"]},
            api_key="test",
        )

    assert "app_categories" in result
    assert "project_files" in result
    assert "炉石传说.lnk" in result["app_categories"]["游戏"]
    assert "GCC六国源数据.xlsx" in result["project_files"]["ROK"]


def test_classify_api_failure_raises():
    with patch("ai_classifier.OpenAI") as mock_cls:
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = Exception("API error")
        mock_cls.return_value = mock_client

        with pytest.raises(RuntimeError, match="AI 分类失败"):
            classify_files(
                shortcuts=[],
                files=[Path("test.xlsx")],
                project_keywords={},
                app_categories={},
                api_key="test",
            )


def test_classify_malformed_json_raises():
    with patch("ai_classifier.OpenAI", return_value=_make_mock_client("this is not json {{{broken")):
        with pytest.raises(RuntimeError, match="AI 分类失败"):
            classify_files(
                shortcuts=[],
                files=[Path("test.xlsx")],
                project_keywords={},
                app_categories={},
                api_key="test",
            )
