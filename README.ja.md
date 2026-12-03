# Simple N-Gon Overlay

[English](./README.md)

<p align="center">
    <img src="./docs/screen.png" width="1010" alt="Simple N-Gon Overlay スクリーン" />
</p>

N-Gon(5個以上の頂点から成る面)をオーバーレイ上で強調表示するシンプルな拡張機能。

## 動作要件

- Blender 4.2 以降

## インストール

1. リリースから `simple_ngon_overlay-x.y.z.zip` をダウンロードします。
2. zip を Blender のビューポートにドラッグ&ドロップするか、**プリファレンス → 機能拡張 → ディスクからインストール** で zip を選択します。

## 使用方法

ビューポートオーバーレイに **N-Gon**セクションが追加され、**N-Gonを強調**・**N-Gonの数**のアイテムが追加されます。
これらの設定はビューポートごとではなく、シーンごとに保存されます。

### N-Gonを強調

オンにするとビューポート上のN-Gonの面がオーバーレイで強調表示されます。
強調表示に使用される色は、プリファレンスの**強調色**で変更することができます。

- オブジェクトモードと編集モードの両方で表示されます。
- モディファイアは無視され、元のメッシュで判定・表示します。サブディビジョンサーフェスなどで形状が変わる場合、強調表示の位置が見た目とずれることがあります。
- X線表示が有効な場合は、隠れた面も強調表示されます。
- 編集モードで非表示にした面は強調表示されません。
- ビューポートのオーバーレイを非表示にすると、強調表示も非表示になります。

### N-Gonの数

オンにするとビューポート上に `N-Gons: 3 / 120` のように、現在選択しているオブジェクトに含まれているN-Gonの面の数と、ビューポートに表示されているすべてのオブジェクトに含まれているN-Gonの面の数が表示されます。
表示位置はプリファレンスの**N-Gonの数の表示位置**(左上・左下)と**N-Gonの数の表示オフセット**で変更することができます。

- 編集モードでは、編集中のメッシュに含まれる面の数が表示されます。
- オブジェクトモードで何も選択していない場合は、表示されているすべてのオブジェクトの数のみ表示されます(例: `N-Gons: 120`)。
- ローカルビューでは、ローカルビューに表示されているオブジェクトだけが数えられます。
- ビューポートのオーバーレイを非表示にすると、数も非表示になります。
- 編集モードで非表示にした面も数に含まれます。
- メッシュを共有しているオブジェクト(リンク複製)は、オブジェクトごとに数えます。

## TIPS

**N-Gonの面を選択する機能はありませんが、標準で編集モードで「選択 → 特性で全選択 → 辺数で面を選択」を使い、条件を以下にすることでN-Gonをまとめて選択する機能がすでにあります。**

- 頂点数: 4
- タイプ: 大きい

## 開発

環境変数 `BLENDER_EXE` に Blender の実行ファイルのパスを設定してください。

```Bash
export BLENDER_EXE="/path/to/blender"
```

```Powershell
$env:BLENDER_EXE = "C:\path\to\blender.exe"
```

### ビルド

`dist/` に拡張機能の zip が生成されます。

#### Bash

```Bash
mkdir -p dist && "$BLENDER_EXE" --factory-startup --command extension build --source-dir src --output-dir dist
```

#### Powershell

```Powershell
New-Item -ItemType Directory -Force dist | Out-Null; & $env:BLENDER_EXE --factory-startup --command extension build --source-dir src --output-dir dist
```

### テスト

#### Bash

```Bash
"$BLENDER_EXE" -b --factory-startup --python-exit-code 1 --python tests/run_tests.py
```

#### Powershell

```Powershell
& $env:BLENDER_EXE -b --factory-startup --python-exit-code 1 --python tests/run_tests.py
```

## ライセンス

[GPL-3.0-or-later](./LICENSE)
