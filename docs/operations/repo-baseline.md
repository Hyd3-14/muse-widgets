# Repository Baseline

この文書は、`repo-template`から生成するHyd3 repositoryの共通前提を記録します。生成先repo固有の運用はここへ大量に戻さず、そのrepoのdocsへ追加してください。

<!-- START docs-toc -->

**目次**

- [責務](#%E8%B2%AC%E5%8B%99)
- [共通仕様](#%E5%85%B1%E9%80%9A%E4%BB%95%E6%A7%98)
- [GitHub Actions baseline](#github-actions-baseline)
- [Labels](#labels)
  - [レビュー要求label](#%E3%83%AC%E3%83%93%E3%83%A5%E3%83%BC%E8%A6%81%E6%B1%82label)
- [文書の目次](#%E6%96%87%E6%9B%B8%E3%81%AE%E7%9B%AE%E6%AC%A1)
- [CIの省略判定](#ci%E3%81%AE%E7%9C%81%E7%95%A5%E5%88%A4%E5%AE%9A)
- [Required files](#required-files)
- [検証](#%E6%A4%9C%E8%A8%BC)
- [mise task](#mise-task)
- [secret content scan](#secret-content-scan)
- [リポジトリ設定](#%E3%83%AA%E3%83%9D%E3%82%B8%E3%83%88%E3%83%AA%E8%A8%AD%E5%AE%9A)
- [GitHub側で残る設定](#github%E5%81%B4%E3%81%A7%E6%AE%8B%E3%82%8B%E8%A8%AD%E5%AE%9A)

<!-- END docs-toc -->

## 責務

- `repo-template`: README、軽量AGENTS、Issue Forms、PR template、labels、CI、Dependabotなど共通baseの元になるファイル一式を置く場所。
- `dotfiles`: `app`、`tooling`、`security`、`dotfiles-public-safe`などproject type固有overlayの管理元と、repo-preflight、repo-bootstrap、branch検査、publish workflow、drift検査など運用仕様と実行ロジックの管理元。overlayをrepo-templateに置かないのは、`Use this template`で作ったrepositoryに使わないoverlayまでコピーされるため。

## 共通仕様

- Issue titleには種別prefixを付けず、Issue Type（Feature、Bug、Chore、Documentation、Test、Security）で分類する。
- PR titleは原則Conventional Commits形式とする。
- PR本文は`ELI5（利用者への変化）`、`関連Issue`、`概要・設計判断`、`変更点`、`検証結果`、`補足・残リスク`の6見出しとする。レビュワーが、誰に何が変わるか、検証の十分性、取り消せるかと影響範囲をPR本文だけで判断できるようにするため。
- branchは`<type>/<issue-number>-<short-summary>`とする。
- label nameは英語、descriptionは日本語とし、`area:`、`status:`、`review:`、`agent:`の4軸を使う。種別と優先度はlabelでは持たず、GitHubのIssue TypeとIssue Fieldsで持つ。
- `area:`は主な対象領域、`status:`は例外状態（相談待ち、ブロック中、レビュー待ち、保留）、`review:`はPRに必要な人間のレビュー行動、`agent:`はAgentへ委任した作業の処理状態を表す。
- 原則として`area:`は主対象を1つ付与する。横断Issueでは`area:`を複数付与してよい。`status:`は必要なIssueに最大1つ付与し、状態が解消したら外す。`review:`はPRに1つ付与する。
- Dependabotは`github-actions`、`npm`、`docker`をweeklyで更新し、minor/patchをgroupingする。更新には7日間のcooldownを設け、majorは人間レビューとする。
- Dependabotのminor/patch更新は、`Dependabot auto-merge eligibility`と、`Baseline static checks`、`GitHub Actions Static Checks`が成功し、非draftの同一repository PRである場合だけ自動マージ対象とする。PRのdraft状態は手動保留の手段として維持する。

## GitHub Actions baseline

`.github/workflows/github-actions-static-checks.yml`は、Hyd3-14/ci の reusable workflow を呼ぶ薄い caller です。実体は`jactionlint`（ShellCheck連携。構文・型と、権限・timeoutなどのポリシーを`.github/jactionlint.yaml`で検査）、`zizmor`、`pinact`を検証し、`jactionlint`成功後、後2者を並列に実行します。集約jobは caller 側に置き、結果を1つの required check「GitHub Actions Static Checks」へまとめます。reusable 経由の check run 名には caller の job id が接頭辞で付き、ruleset と Dependabot auto-merge が完全一致で参照する必須 check 名と合わなくなるためです。

全workflowでは、次の規約を共通baselineとします。

- 各jobに必要最小限の`permissions`と合理的な`timeout-minutes`を明示する。
- 外部Actionとreusable workflowはfull 40-character commit SHAへ固定し、SHA横のversion annotationを維持する。
- `actions/checkout`では`persist-credentials: false`を指定する。
- secretをworkflow/job-level `env`へ広げず、必要なstepの`with`またはstep-level `env`へ限定する。
- GitHub contextの値をshellへ渡す場合はstep-level `env`を介し、shell内では環境変数をquoteする。静的なAction inputは`with`に置く。

Dependabotのmetadata取得・label付与とrequired check後のauto-mergeには、repository tokenでのAPI操作が必要なため`pull_request_target`と`workflow_run`を使います。metadata取得は`pull_request_target`側で行い、minor/patchだけ`Dependabot auto-merge eligibility` checkを成功させます。`workflow_run`側は`branches` filterを使わず、解決したPRのbase branch、repository、author、draft状態、同checkの最新結果、required checksをAPIで再確認します。これらのworkflowはPR codeをcheckoutせず、`pull_request_target`の対象branchを`main`へ限定し、zizmorの`dangerous-triggers`に対する局所ignoreへ理由を記録しています。新しい特権処理をこの経路へ追加する場合は、別途セキュリティレビューが必要です。

## Labels

`.github/labels.yml`を宣言の基準にします。共通baselineは次の18 labelsです。

- `area: app`、`area: database`、`area: dependency`、`area: devex`、`area: ci`、`area: deployment`
- `status: needs-discussion`、`status: blocked`、`status: in-review`、`status: on-hold`
- `review: routine`、`review: human`、`review: decision`、`review: formal-verification`
- `agent: ready`、`agent: running`、`agent: blocked`、`agent: done`

`area:`は主対象の目安であり、repo固有の領域（特定のサブシステム等）は生成先で追加してよい。追加した`area:`のうち汎用性があるものは、templateへ還流する。

種別はIssue Typeで持ちます。共通の種別はFeature、Bug、Chore、Documentation、Test、Securityの6種で、Issue Formの`type:`キーが起票時に自動で設定します。優先度と期日はIssue Fieldsで持ちます（Priority、Start date、Target date）。旧`priority:` labelとの対応は、P0がUrgent、P1がHigh、P2がMediumです。Lowは優先度を付けないIssueの受け皿（いつかやる保管枠）とします。Issue Fieldsの値はIssue FormやURLからは設定できないため、Issueのサイドバー、Projects、API、GitHub Actionsのいずれかで設定します。TypeにpinしたFieldsだけがIssue画面へ自動表示されます。

既存labelを移行する場合は、共通scriptへrepo固有の対応表を埋め込まず、対象repoの実行時に`--rename OLD=NEW`を明示します。GitHub APIの改称を使うため、既存Issue/PRへの付与を保ったまま移行できます。削除を伴う場合は、先にdry-runで差分と利用状況を確認してください。

`status:`は例外状態の印としてだけ使います。通常の進捗（未着手、作業中、完了）はGitHub ProjectsのStatus（Todo、In Progress、Done）を基準とし、Projectの組み込み自動化で動かします。完了はGitHub IssueのOpen/Closedで判断し、`status: done`や`status: closed`は追加しません。

### レビュー要求label

`review:*` labelは、そのPRに対してレビュワーが次に取る行動を表します。Issue Typeや`area:*`が変更の種類・領域を表すのに対し、`review:*`は「人間が見る必要があるか」「人間の意思決定を待つ必要があるか」をPR一覧から判別するために使います。

PR作成者またはAI Agentは、PR作成時に変更内容と関連Issueを確認し、次のいずれか1つを付けます。

| label | 意味 | 代表例 |
| --- | --- | --- |
| `review: routine` | 通常のCI・レビュー手順で進められ、個別の人間判断を必須としない | 誤字修正、既存方針に沿ったpatch / minorの依存更新、挙動を変えないtestや文書の追加 |
| `review: human` | merge前に人間による内容確認が必要 | 画面や外部から見える挙動の変更、開発フロー・hook・CI・Agent向け指示の変更、DB migration、既存仕様に沿った認証・認可の変更 |
| `review: formal-verification` | 形式検証で担保できる変更で、人間のmerge前確認を必須としない | 形式検証の対象になっている不変条件・型・契約の変更で、検証が通っているもの |
| `review: decision` | 仕様・権限・運用・Production等の意思決定が確定するまでmergeしない | 未確定の仕様、権限や役割の新設・変更、データの保持・削除の決定、Production・deploy・secret運用の変更 |

分類では次を守ります。

- 1つのPRに`review:*`を複数付けない。複数に当てはまる場合は、より上位（`routine`／`formal-verification` < `human` < `decision`）の1つだけを付ける。
- `review:*`が付いていないPRを`review: routine`とみなさない。未設定は分類漏れとして扱い、気づいた人が分類する。
- 次の領域を含むPRは`review: routine`にしない。既存仕様の範囲内なら`review: human`以上、新しい判断を含むなら`review: decision`にする。
  - 認証・認可、権限・役割
  - DB schema、migration、seed
  - Production、deploy、secret、credentialの扱い
  - 主要な開発フロー（Git hook、CI、PR・レビュー手順、`AGENTS.md`、Agent向けSkill）、大きな依存・frameworkの変更
- 変更ファイルの種類だけで`review: routine`へ格下げしない。上位への引き上げは、作成者・レビュワー・AI Agentの誰でもいつでも行える。引き下げる場合は、理由をPRに記載する。

人間による確認や判断が必要なPRは、GitHubのPR一覧で次のように検索できます。

```text
is:pr is:open label:"review: human"
is:pr is:open label:"review: decision"
is:pr is:open -label:"review: routine" -label:"review: human" -label:"review: decision" -label:"review: formal-verification"
```

最後の検索は、分類漏れのPRを見つけるために使います。`review:*`はレビュー要求だけを表し、merge可能かどうかの判定、AIレビューの実行、GitHub ProjectsのStatusによる工程管理は担いません。

## 文書の目次

長いMarkdownには、見出しから生成した目次を置きます。`scripts/docs-toc-targets.json`へ対象文書を追加し、文書のタイトル見出しの後に次のmarkerを1組置いてから`./scripts/docs-toc`を実行します。

```markdown
<!-- START docs-toc -->
<!-- END docs-toc -->
```

- 目次には第2・第3階層の見出しを含めます。既存文書が第1階層で章を分けている場合は、対象に`"includeTopLevelSections": true`を指定します。
- anchorはGitHubの見出しIDと同じ規則で計算し、同名見出しの番号には目次に出さない見出しも数えます。コードブロック内の見出しは無視します。
- `./scripts/docs-toc --check`は書き換えずに更新漏れを検出し、Baseline CIで実行します。見出しを変えたら`./scripts/docs-toc`で再生成してください。
- 生成はPython標準libraryだけで行い、Node.jsなどの追加依存を要求しません。

## CIの省略判定

`scripts/ci-changes`は、PRの変更pathから重い検証jobを省略できるかを判定し、`run_heavy`を出力します。Baseline CIの`changes` jobが実行し、判定結果と理由をjob summaryに記録します。共通baseの`Baseline static checks`は軽いため、常に実行します。

- 省略を許可するのは、検証結果に影響しないと確認したpathだけです（README等の文書、`docs/**/*.md`、Issue Form、PR template、`.github/labels.yml`）。
- 許可一覧にないpath、renameの元path、PR以外のevent、SHAの不足、差分取得の失敗では、必ず`run_heavy=true`にします。
- 生成先repoでbuild、test、E2Eなどの重いjobを追加する場合は、`needs: changes`と`if: needs.changes.outputs.run_heavy == 'true'`を付けます。`if`で省略したjobはskippedとなり、required checkを満たします。
- 生成先repoで文書から検証対象を生成する場合など、文書変更が検証結果に影響するなら、許可一覧から外してください。

## Required files

- `README.md`
- `AGENTS.md`
- `CLAUDE.md`（`@AGENTS.md`だけを書く）
- `mise.toml`、`mise.lock`
- `SECURITY.md`
- `.editorconfig`
- `.gitattributes`
- `.gitignore`
- `.github/repo-baseline.yml`
- `.github/labels.yml`
- `.github/ISSUE_TEMPLATE/bug.yml`
- `.github/ISSUE_TEMPLATE/feature.yml`
- `.github/ISSUE_TEMPLATE/chore.yml`
- `.github/PULL_REQUEST_TEMPLATE/default.md`（canonical）
- `.github/pull_request_template.md`（GitHub自動読み込み用。canonicalと同一内容）
- `.github/workflows/ci.yml`
- `.github/workflows/dependabot-triage.yml`
- `.github/workflows/automerge-dependabot.yml`
- `.github/workflows/github-actions-static-checks.yml`
- `scripts/ci-changes`
- `scripts/docs-toc`
- `scripts/docs-toc-targets.json`
- `scripts/check-baseline`
- `scripts/baseline-static-checks`

## 検証

```sh
mise install
mise run validate
zizmor --collect=all .
pinact run --check --verify-comment
```

`pinact`はversion annotationの検証時にGitHub APIを使うため、必要に応じてstep-levelの`GITHUB_TOKEN`またはローカルの認証済み環境を用意します。`mise run validate`はBaseline CIが呼ぶものと同じtaskで、必須file、空白、secretらしいfile名、workflowのpermissions、template契約、文書の目次、`scripts/tests`のunit test、jactionlint、ShellCheck、gitleaksを実行します。zizmor、pinactは`GitHub Actions Static Checks` workflowで実行します。

## mise task

開発toolは`mise.toml`でversionを指定し、`mise.lock`でchecksumまで固定します。toolを追加・更新したら`mise lock`を実行し、`mise.lock`も一緒にcommitします。`minimum_release_age`により、公開から7日未満のreleaseは選びません。

task名は全repositoryで次の意味に揃えます。中身はrepositoryごとに違ってよいですが、同じ意味の作業には同じ名前を使います。

| task | 意味 | baseの状態 |
| --- | --- | --- |
| `validate` | mergeの前提になるhard gateをすべて実行する。Baseline CIはこのtaskだけを呼ぶ | 定義済み |
| `lint` | 変更しない静的検査 | 定義済み（jactionlint、ShellCheck） |
| `fmt` | formatterなどでfileを書き換える | 定義済み（文書の目次を再生成） |
| `test` | 自動テストを実行する | 定義済み（`scripts/tests`のunit test） |
| `<対象>:check`、`<対象>:scan` | 特定の対象の検査 | `baseline:check`、`docs:check`、`secrets:scan`を定義済み |

repository固有の検査を足すときは、taskを追加して`validate`の`depends`へ加えます。CIへ直接stepを足さず、ローカルとCIで同じ検査を実行できる状態を保ちます。

## secret content scan

`secrets:scan`はgitleaksで、commit履歴、未stageの変更、stage済みの変更を検査します。未追跡のfileは検査しないため、commit前に`git add`してから`mise run validate`を実行すると確実です。CLIとして動かすため、GitHubのsecret scanningやgitleaks-actionのlicenseは不要です。

誤検知は、secretを削除・rotateできないことを確認したうえで、理由を書いて`.gitleaksignore`へfingerprintを追加します。

dotfiles側の`repo-preflight --agent`とcross-repo drift検査は、生成先repoへ必要な場合だけ適用します。

## リポジトリ設定

Pull Requestsのマージ方法やauto-mergeの可否などのリポジトリ設定は、`.github/repo-baseline.yml`の`repository_settings`を宣言の基準にします。共通baselineは次の値です。

- マージ方法はmerge commit、squash、rebaseのすべてを許可する
- `allow_auto_merge`はtrueとする。Dependabotのminor/patch更新の自動マージは、この設定が前提になる
- `allow_update_branch`はfalseとする
- `delete_branch_on_merge`はtrueとし、マージしたPRのブランチを自動で消す
- merge commitとsquashの既定メッセージは、タイトルをPRタイトル（`PR_TITLE`）、本文を空（`BLANK`）とする

適用は`scripts/apply-repo-settings`で行います。`--dry-run`で宣言と実物のズレを確認し、`--apply`でGitHub APIから流します。

```bash
python3 scripts/apply-repo-settings --repo OWNER/REPO --dry-run
python3 scripts/apply-repo-settings --repo OWNER/REPO --apply
```

生成先repoでは、リポジトリを作った直後と、宣言を変更したときに実行します。値の変更はtemplate側の`repository_settings`を正として還流します。

default branchのrulesetも宣言と適用に寄せます。宣言は`rulesets/default-branch.json`（PR必須・承認0件、必須チェックは`Baseline static checks`と`GitHub Actions Static Checks`、force pushと削除の禁止、required_linear_history）で、適用は`scripts/apply-rulesets`で行います。rulesetは個人アカウントのprivateリポジトリでも使えます。ただし必須チェックは、そのリポジトリで実際に走るcheckでなければマージを止めてしまうため、適用前にdry-runと合わせてcheckの有無を確認します。

```bash
python3 scripts/apply-rulesets --repo OWNER/REPO --dry-run
python3 scripts/apply-rulesets --repo OWNER/REPO --apply
```

対象リポジトリがbaselineのどこまで来ているかは、`scripts/check-baseline`でまとめて確認できます。labels、リポジトリ設定、rulesetの3領域について一致か差分かを表示し、差分があれば終了コード1を返します。rulesetの必須チェックに対応するworkflowが無い場合は、適用するとマージが止まる旨も警告します。

```bash
python3 scripts/check-baseline --repo OWNER/REPO
```

## GitHub側で残る設定

Dependabot alerts、secret scanning、private vulnerability reporting、secrets、GitHub App権限はファイルから自動適用しません。共通baseは追加のGitHub Code Security / Advanced Security機能を要求せず、Dependency Reviewなど利用条件のあるcheckは生成先repoでoptionalに追加します。`manual-tasks.md`に確認項目を残します。
