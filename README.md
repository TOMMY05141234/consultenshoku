# CONSULT CAREER NOTE

MyVision・AXIS Agent・ASSIGNの比較と、コンサル転職・ITコンサル転職の記事を掲載する静的サイトです。

## Cloudflare Workersで公開

- 接続するリポジトリ：TOMMY05141234/consultenshoku
- Production branch：main
- Build command：空欄
- Deploy command：`npx wrangler deploy`
- Root directory：リポジトリ直下

`wrangler.jsonc`の`assets.directory`で`./dist`を指定しています。Workerスクリプトやビルドは不要です。Git連携後、mainへの更新が自動デプロイされます。各記事はディレクトリ内のindex.htmlで配信し、存在しないURLは404になります。

Pagesを新規に使う場合は、PagesプロジェクトでFramework=None、Build command=空欄、Build output directory=distを指定します。現在のwrangler.jsoncはWorkers用です。

## 2026-10-16 更新

比較ページ下部（`/#career-guide`）に20代向けの記事LP全文を掲載し、単独版は`/career-20s/`に残しています。3社の求人数表示は「業界求人多数」に統一し、各社への相談・公式サイト・ロゴのリンクはA8経由です。目次・比較セクションへの移動や記事ナビゲーション、公的データの出典リンクは用途に応じて保持しています。`/release.json`で公開版を確認できます。

## 記事の追加（2027-01-01から）

- `content/<slug>.html`：記事の原稿。先頭のJSONに題名・要点・FAQ・出典、`<!--body-->`のあとに本文
- `content/catalog.json`：テーマ別の記事一覧。新しい記事はここに1行足す
- `python3 tools/build.py`：記事ページ、`/articles/`の目次、全下層ページのメニュー、各記事の目次、サイトマップをまとめて作り直す。最後に、Google広告のタグ（`/tracking.js`）とA8の計測画像が全ページにあるかを調べ、足りなければ止まる

`dist`だけが公開されます。`content`と`tools`は公開されません。古い記事は`dist/<slug>/index.html`を直接直します。

## 更新時の注意

`dist`が公開ファイルです。A8の申込先はHTMLと`dist/affiliate-links.json`の両方に設定しています。変更する際は両方を更新してください。各ページに3社の計測画像を設置しています。成果条件・掲載サイトの登録はA8側で確認してください。

おすすめ記事は、このブラウザ内の閲覧記事・選択テーマで並び替えます。履歴はサーバーに送信せず、読者がリセットできます。数字の出典は本文および`dist/evidence-sources.json`に記載しています。

会社ロゴは公式サイトの画像を使用し、写真は生成したイメージ画像です。

## GA4

`python3 tools/set_ga4.py G-XXXXXXXXXX` で、トップと全下層ページに測定IDが入ります。A8リンクのクリックは `affiliate_click`（advertiser、cta_position、link_text）としてGA4にも送られます。
