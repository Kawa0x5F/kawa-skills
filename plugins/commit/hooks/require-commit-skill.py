#!/usr/bin/env python3
"""Bash の git commit を、commit スキルが起動済みのときだけ通す PreToolUse hook。

判定:
- Bash のコマンドに git commit が含まれなければ何もしない。
- transcript を読み、直近のユーザーの発言以降に commit スキル
  (Skill ツールの commit:commit、または /commit:commit) が起動されていれば通す。
- 起動されていなければ deny し、commit スキルを使うよう Claude に伝える。

環境変数 COMMIT_SKILL_GUARD=off で無効にできる。
判定できない場合 (入力や transcript が読めない等) は通す。
"""

import json
import os
import re
import sys

SKILL_NAMES = {"commit", "commit:commit"}

# git [グローバルオプション...] commit を検出する。commit-tree などは対象外。
GIT_COMMIT_RE = re.compile(
    r"(?:^|[;&|(`\s])git"
    r"(?:\s+(?:-C\s+\S+|-c\s+\S+|--[\w-]+(?:=\S+)?|-[a-zA-Z]))*"
    r"\s+commit(?=$|[\s;&|)`])"
)
COMMAND_NAME_RE = re.compile(r"<command-name>/?([^<]+)</command-name>")

DENY_REASON = (
    "このリポジトリでは git commit を commit スキル経由で実行します。"
    "Skill ツールで commit:commit を起動し、その手順 (変更範囲の確定、"
    "commit:commit-worker による評価、検証) に従ってから commit してください。"
    "commit スキルは直近のユーザーの発言以降に起動されている必要があります。"
)


def allow():
    sys.exit(0)


def deny(reason):
    json.dump(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason,
            }
        },
        sys.stdout,
        ensure_ascii=False,
    )
    sys.exit(0)


def is_human_prompt(entry):
    """ユーザーが入力した発言か (tool_result やシステム挿入ではないか)。"""
    if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isSidechain"):
        return False
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return True
    if isinstance(content, list):
        return not any(
            isinstance(b, dict) and b.get("type") == "tool_result" for b in content
        )
    return False


def invokes_commit_skill(entry):
    message = entry.get("message") or {}
    content = message.get("content")
    if entry.get("type") == "assistant" and isinstance(content, list):
        for block in content:
            if (
                isinstance(block, dict)
                and block.get("type") == "tool_use"
                and block.get("name") == "Skill"
                and str((block.get("input") or {}).get("skill", "")).lstrip("/")
                in SKILL_NAMES
            ):
                return True
    if entry.get("type") == "user":
        texts = []
        if isinstance(content, str):
            texts.append(content)
        elif isinstance(content, list):
            texts.extend(
                b.get("text", "")
                for b in content
                if isinstance(b, dict) and b.get("type") == "text"
            )
        for text in texts:
            for name in COMMAND_NAME_RE.findall(text):
                if name.strip() in SKILL_NAMES:
                    return True
    return False


def skill_active_in_current_turn(transcript_path):
    """直近のユーザーの発言以降に commit スキルが起動されたか。判定不能なら None。"""
    try:
        with open(transcript_path, encoding="utf-8") as f:
            lines = f.readlines()
    except OSError:
        return None
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if not isinstance(entry, dict):
            continue
        if invokes_commit_skill(entry):
            return True
        if is_human_prompt(entry):
            return False
    return False


def main():
    if os.environ.get("COMMIT_SKILL_GUARD", "").lower() in {"off", "0", "false"}:
        allow()
    try:
        data = json.load(sys.stdin)
    except ValueError:
        allow()
    if data.get("tool_name") != "Bash":
        allow()
    command = str((data.get("tool_input") or {}).get("command", ""))
    if not GIT_COMMIT_RE.search(command):
        allow()
    transcript_path = data.get("transcript_path")
    if not transcript_path:
        allow()
    if skill_active_in_current_turn(transcript_path) is False:
        deny(DENY_REASON)
    allow()


if __name__ == "__main__":
    main()
