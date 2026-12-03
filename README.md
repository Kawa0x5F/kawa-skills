# kawa-skills

Kawa0x5F の Claude Code プラグインマーケットプレイスです。

## プラグイン

| 名前 | 内容 |
|---|---|
| `commit` | `commit` スキル、`commit-worker` agent、commit ハーネスの組。Gitの変更を複数のworkerでレビューし、commitの可否、分割、メッセージを評価してからローカルcommitを実行する |

## 使い方

private リポジトリなので、GitHub にアクセスできる認証が必要です。

```
/plugin marketplace add Kawa0x5F/kawa-skills
/plugin install commit@kawa-skills
```

リポジトリの `.claude/settings.json` で有効にする場合は次のように書きます。

```json
{
  "extraKnownMarketplaces": {
    "kawa-skills": {
      "source": { "source": "github", "repo": "Kawa0x5F/kawa-skills" }
    }
  },
  "enabledPlugins": {
    "commit@kawa-skills": true
  }
}
```

プラグインの agent は `commit:commit-worker` という名前で呼び出されます。

## commit ハーネス

`commit` プラグインを有効にすると、PreToolUse hook（`plugins/commit/hooks/`）が Bash の `git commit` を検査します。直近のユーザーの発言以降に `commit:commit` スキルが起動されていなければ commit を止め、スキルを起動するよう Claude に伝えます。スキルの手順の中で実行する `git commit` はそのまま通ります。

- `.claude/settings.json` でプラグインを有効にしたリポジトリでは、クラウドのセッションでも同じハーネスが効きます。
- hook の実行には `python3` が必要です。見つからない場合や transcript を読めない場合は commit を止めません。
- 一時的に無効にするには、環境変数 `COMMIT_SKILL_GUARD=off` を設定します。
