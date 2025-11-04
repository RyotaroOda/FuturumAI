# docs/effects-dsl.md
# Effects DSL (ドメイン固有言語) 仕様書 v0.1

このドキュメントは、FuturumAIプロジェクトのデータカタログ全体で使用されるイベント/トリガーDSLの語彙と構造を定義します。

## 1. 基本構造

DSLは、トリガーオブジェクトの配列で構成され、主に特性、持ち物、技の`triggers`プロパティに記述されます。

```json
"triggers": [
  {
    "event": "EventName",
    "phase": "EventPhase",
    "predicate": { ... },
    "effect": { ... } or [ { ... } ],
    "priority": 0
  }
]
```

- **event**: (必須) この効果を発動させるゲーム内イベントの名前。
- **phase**: (任意) `onDamageCalc`のような、より大きなイベント内のサブフェーズ。
- **predicate**: (任意) 効果が発動するために、すべて真 (true) である必要がある条件の集合。
- **effect**: (必須) 実行されるアクション。単一のオブジェクト、または複数のオブジェクトの配列。
- **priority**: (任意) 同じイベントで発動する効果の実行順序。数値が大きいほど後に解決されます。

## 2. イベント (Event) の語彙

エンジンは以下のイベント名を認識します。

| イベント名 | 説明 |
| :--- | :--- |
| `onSwitchIn` | ポケモンが戦闘に登場した時に発動します。(例: いかく, ステルスロック) |
| `onDamaged` | ポケモンがダメージを受けた時に発動します。(例: マルチスケイル) |
| `onDamageCalc` | ダメージ計算式の途中で発動します。`phase`の指定が必須です。|
| `onTryGrantStatus` | 主要状態異常（やけど等）が付与される直前に発動します。(例: ラムのみ) |
| `onTryGrantVolatile` | 揮発性状態変化（こんらん等）が付与される直前に発動します。 |
| `onStatStageChange` | 能力ランクが変化した時に発動します。(例: まけんき, いかくに対するせいしんりょく) |
| `onTryMove` | 技が実行される前に、その技が使用可能かチェックするために発動します。(例: ちょうはつ, アンコール) |
| `onSpeedCalc` | 行動順を決定するために、ポケモンの最終的な素早さを計算する際に発動します。 |
| `onResidual` | ターン終了時に、定数ダメージや回復処理のために発動します。(例: やけど, やどりぎのタネ) |
| `onTurnEnd` | 汎用的なターン終了時の処理フックです。 |
| `beforeMove` | 技を選択した後、使用する直前に発動します。 |

## 3. 効果タイプ (Effect Type) の語彙

| 効果タイプ名 | 説明と`params` |
| :--- | :--- |
| `damageMultiplier`| 最終ダメージに乗算補正をかけます。`params: { multiplier: number }`。(例: マルチスケイル) |
| `statMultiplier` | 特定のステータス実数値に乗算補正をかけます。`params: { stat: "atk"\|..., multiplier: number }`。(例: やけど) |
| `statStageChange` | 能力ランクを変化させます。`params: { atk: number, spe: number, ... }`。(例: りゅうのまい) |
| `recoil` | 反動ダメージを与えます。`params: { percentOf: "maxHp", amount: number, ... }`。 |
| `drain` | 相手からHPを吸収します。`params: { percentOf: "maxHp", amount: number, recipient: "sourceSlot" }`。 |
| `blockEffect` | 現在のイベントの進行を妨げます。パラメータはありません。(例: せいしんりょく) |
| `consumeItem` | 使用者が自身の持ち物を消費します。パラメータはありません。(例: ラムのみ) |
| `failMove` | 現在選択している技を失敗させます。`params: { reason: string }`。 |
| `incrementCounter`| 名前付きのカウンタを1増やします。`params: { counter: "toxic" }`。 |
| `damageByEffectiveness` | タイプ相性に基づいてダメージを与えます。`params: { basePercent: 12.5 }`。(例: ステルスロック) |

## 4. 述語 (Predicate) の語彙

| 述語 | 説明 | 使用例 |
| :--- | :--- | :--- |
| `user.hpIsFull` | 効果の発動者のHPが満タンの場合にtrueになります。 | `{ "user.hpIsFull": true }` |
| `move.category` | 使用されている技のカテゴリーをチェックします。 | `{ "move.category": "physical" }` |
| `volatileId` | 付与されようとしている揮発性状態変化のIDをチェックします。 | `{ "volatileId": "flinch" }` |
| `source.abilityId`| 効果の発生源の特性IDをチェックします。 | `{ "source.abilityId": "intimidate" }` |
| `sideConditionPresent`| サイド（場）に特定の状態が存在するかチェックします。 | `{ "sideConditionPresent": "entry_hazards" }` |
| `randomChance` | 1〜100の乱数抽選を行い、指定値以下の場合にtrueになります。 | `{ "randomChance": 25 }` |
| `not` | 内側の述語を反転させます。 | `{ "not": { "user.abilityId": "guts" } }` |
| `$neVar` | (高度) エンティティに保存された変数と比較し、等しくない場合にtrueになります。 | `{ "move.id": { "$neVar": "self.volatile.encore.lockedMoveId" } }`|

