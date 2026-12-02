# kawa-skills

Kawa0x5F の Claude Code プラグインマーケットプレイスです。

## プラグイン

| 名前 | 内容 |
|---|---|
| `commit` | `commit` スキルと `commit-worker` agent の組。Gitの変更を複数のworkerでレビューし、commitの可否、分割、メッセージを評価してからローカルcommitを実行する |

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
