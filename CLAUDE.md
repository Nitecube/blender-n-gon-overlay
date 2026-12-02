# プロジェクト概要

5個以上の頂点を持つ面を検出しオーバーレイとして表示するBlender用アドオン。
機能については /docs/features.md を参照する。

## フォルダ構成

- /docs
  - このフォルダ以下にドキュメントを格納する
- /src
  - このフォルダ以下にソースファイルを格納する（Extension のビルド対象）
- /tests
  - Blender 上で実行するユニットテストを格納する

## Agent skills

### Issue tracker

Issues are tracked in GitHub Issues (Nitecube/blender-n-gon-overlay) via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Uses the default five-role vocabulary (needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.
