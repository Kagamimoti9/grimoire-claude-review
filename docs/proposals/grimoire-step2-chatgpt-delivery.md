# GRIMOIRE｜共同開発 第2工程・ChatGPT担当分納品（全文記録）

- 日付：2026-12-02
- 出典：ChatGPT会議室 https://chatgpt.com/c/6b0fa01e-9d8c-83ee-9437-1c5d3c019b12
- 注記：以下はChatGPTの納品文の全文転記（省略なし）。

---

GRIMOIRE｜共同開発 第2工程・ChatGPT担当分納品

Museの第1工程完了報告を確認しました。探索基盤は報告された仕様を維持し、第2工程では魔法データ・敵データ・素材データ・戦闘ルールを納品します。

実装上の注意： INTERFACES.mdと既存のdata.gdの実ファイルは未共有のため、報告された辞書構造に準拠しています。既存IDとの対応、演出パラメータの型についてはMuse側で統合時に確認してください。Godotでの実行検証は未実施です。

## 1. data/spell_catalog.gd

初期3種、中位6種、最上位3種の全12魔法。JSON保存可能な辞書形式とし、標準クラスとの名前衝突を避けるためclass_nameは使用しません。

```gdscript
extends RefCounted

# GRIMOIRE Spell Catalog v0.2
# 12 spells / 3 elements / 3 tiers
#
# element: fire / ice / lightning
# color: HEX string
# speed: projectile speed (m/s)
# radius: effect radius (m)
# trail: bool
# hitstop_ms: milliseconds
# camera_shake: camera displacement (m)
#
# evolves_from:
# Primary parent for display.
# Actual evolution validation uses
# source_spell.evolves_to.
#
# All data is JSON serializable.

const STARTER_IDS: Array[String] = [
	"fireball",
	"ice_lance",
	"thunderbolt"
]

const SPELLS: Dictionary = {

	# ==========================================
	# FIRE - TIER 1
	# ==========================================

	"fireball": {
		"id": "fireball",
		"name": "火球",
		"element": "fire",
		"power": 26,
		"mp_cost": 5,
		"tier": 1,
		"evolves_from": "",
		"evolves_to": [
			"flame_burst",
			"burning_field"
		],
		"effect_params": {
			"shape": "orb",
			"speed": 14.0,
			"radius": 0.65,
			"color": "#FF772B",
			"trail": true,
			"hitstop_ms": 45,
			"camera_shake": 0.035
		}
	},

	# ==========================================
	# FIRE - TIER 2
	# ==========================================

	"flame_burst": {
		"id": "flame_burst",
		"name": "爆炎弾",
		"element": "fire",
		"power": 49,
		"mp_cost": 12,
		"tier": 2,
		"evolves_from": "fireball",
		"evolves_to": [
			"inferno_dragon"
		],
		"effect_params": {
			"shape": "explosion",
			"speed": 17.0,
			"radius": 1.8,
			"color": "#FF541F",
			"trail": true,
			"hitstop_ms": 75,
			"camera_shake": 0.085
		}
	},

	"burning_field": {
		"id": "burning_field",
		"name": "灼熱領域",
		"element": "fire",
		"power": 28,
		"mp_cost": 10,
		"tier": 2,
		"evolves_from": "fireball",
		"evolves_to": [
			"inferno_dragon"
		],
		"effect_params": {
			"shape": "fire_field",
			"speed": 10.0,
			"radius": 2.8,
			"color": "#FF9638",
			"trail": false,
			"hitstop_ms": 55,
			"camera_shake": 0.055
		}
	},

	# ==========================================
	# FIRE - TIER 3
	# ==========================================

	"inferno_dragon": {
		"id": "inferno_dragon",
		"name": "炎竜召喚",
		"element": "fire",
		"power": 98,
		"mp_cost": 26,
		"tier": 3,
		"evolves_from": "flame_burst",
		"evolves_to": [],
		"effect_params": {
			"shape": "dragon",
			"speed": 18.0,
			"radius": 3.4,
			"color": "#FF420D",
			"trail": true,
			"hitstop_ms": 110,
			"camera_shake": 0.16
		}
	},

	# ==========================================
	# ICE - TIER 1
	# ==========================================

	"ice_lance": {
		"id": "ice_lance",
		"name": "氷槍",
		"element": "ice",
		"power": 24,
		"mp_cost": 4,
		"tier": 1,
		"evolves_from": "",
		"evolves_to": [
			"crystal_lances",
			"frost_barrier"
		],
		"effect_params": {
			"shape": "lance",
			"speed": 19.0,
			"radius": 0.5,
			"color": "#74DFFF",
			"trail": true,
			"hitstop_ms": 40,
			"camera_shake": 0.025
		}
	},

	# ==========================================
	# ICE - TIER 2
	# ==========================================

	"crystal_lances": {
		"id": "crystal_lances",
		"name": "氷晶連槍",
		"element": "ice",
		"power": 48,
		"mp_cost": 12,
		"tier": 2,
		"evolves_from": "ice_lance",
		"evolves_to": [
			"absolute_zero_dragon"
		],
		"effect_params": {
			"shape": "multi_lance",
			"speed": 23.0,
			"radius": 1.1,
			"color": "#A3F5FF",
			"trail": true,
			"hitstop_ms": 65,
			"camera_shake": 0.065
		}
	},

	"frost_barrier": {
		"id": "frost_barrier",
		"name": "絶氷結界",
		"element": "ice",
		"power": 22,
		"mp_cost": 9,
		"tier": 2,
		"evolves_from": "ice_lance",
		"evolves_to": [
			"absolute_zero_dragon"
		],
		"effect_params": {
			"shape": "barrier",
			"speed": 12.0,
			"radius": 2.1,
			"color": "#B7E9FF",
			"trail": false,
			"hitstop_ms": 50,
			"camera_shake": 0.035
		}
	},

	# ==========================================
	# ICE - TIER 3
	# ==========================================

	"absolute_zero_dragon": {
		"id": "absolute_zero_dragon",
		"name": "極氷竜召喚",
		"element": "ice",
		"power": 85,
		"mp_cost": 23,
		"tier": 3,
		"evolves_from": "crystal_lances",
		"evolves_to": [],
		"effect_params": {
			"shape": "dragon",
			"speed": 15.0,
			"radius": 3.6,
			"color": "#60DEFF",
			"trail": true,
			"hitstop_ms": 105,
			"camera_shake": 0.12
		}
	},

	# ==========================================
	# LIGHTNING - TIER 1
	# ==========================================

	"thunderbolt": {
		"id": "thunderbolt",
		"name": "雷撃",
		"element": "lightning",
		"power": 25,
		"mp_cost": 5,
		"tier": 1,
		"evolves_from": "",
		"evolves_to": [
			"chain_lightning",
			"thunder_seal"
		],
		"effect_params": {
			"shape": "bolt",
			"speed": 38.0,
			"radius": 0.7,
			"color": "#E4CEFF",
			"trail": true,
			"hitstop_ms": 45,
			"camera_shake": 0.04
		}
	},

	# ==========================================
	# LIGHTNING - TIER 2
	# ==========================================

	"chain_lightning": {
		"id": "chain_lightning",
		"name": "連鎖雷",
		"element": "lightning",
		"power": 50,
		"mp_cost": 12,
		"tier": 2,
		"evolves_from": "thunderbolt",
		"evolves_to": [
			"heavenstorm_dragon"
		],
		"effect_params": {
			"shape": "chain",
			"speed": 45.0,
			"radius": 1.7,
			"color": "#B498FF",
			"trail": true,
			"hitstop_ms": 70,
			"camera_shake": 0.075
		}
	},

	"thunder_seal": {
		"id": "thunder_seal",
		"name": "雷神の刻印",
		"element": "lightning",
		"power": 30,
		"mp_cost": 10,
		"tier": 2,
		"evolves_from": "thunderbolt",
		"evolves_to": [
			"heavenstorm_dragon"
		],
		"effect_params": {
			"shape": "sigil",
			"speed": 25.0,
			"radius": 1.9,
			"color": "#E2C4FF",
			"trail": false,
			"hitstop_ms": 65,
			"camera_shake": 0.065
		}
	},

	# ==========================================
	# LIGHTNING - TIER 3
	# ==========================================

	"heavenstorm_dragon": {
		"id": "heavenstorm_dragon",
		"name": "天雷竜召喚",
		"element": "lightning",
		"power": 92,
		"mp_cost": 25,
		"tier": 3,
		"evolves_from": "chain_lightning",
		"evolves_to": [],
		"effect_params": {
			"shape": "dragon",
			"speed": 32.0,
			"radius": 3.2,
			"color": "#D6B5FF",
			"trail": true,
			"hitstop_ms": 110,
			"camera_shake": 0.15
		}
	}
}


# ==========================================
# PUBLIC API
# ==========================================

static func has_spell(id: String) -> bool:
	return SPELLS.has(id)


static func get_spell(id: String) -> Dictionary:
	if not SPELLS.has(id):
		return {}

	var spell: Dictionary = SPELLS[id]
	return spell.duplicate(true)


static func get_all_spells() -> Array[Dictionary]:
	var result: Array[Dictionary] = []

	for id in SPELLS.keys():
		result.append(get_spell(str(id)))

	return result


static func get_starter_spells() -> Array[Dictionary]:
	var result: Array[Dictionary] = []

	for id in STARTER_IDS:
		result.append(get_spell(id))

	return result


static func get_spells_by_element(
	element: String
) -> Array[Dictionary]:

	var result: Array[Dictionary] = []

	for id in SPELLS.keys():
		var spell: Dictionary = SPELLS[id]

		if spell["element"] == element:
			result.append(spell.duplicate(true))

	return result


static func get_spells_by_tier(
	tier: int
) -> Array[Dictionary]:

	var result: Array[Dictionary] = []

	for id in SPELLS.keys():
		var spell: Dictionary = SPELLS[id]

		if int(spell["tier"]) == tier:
			result.append(spell.duplicate(true))

	return result


static func get_evolution_options(
	id: String
) -> Array[Dictionary]:

	var result: Array[Dictionary] = []
	var source: Dictionary = get_spell(id)

	if source.is_empty():
		return result

	for target_id in source["evolves_to"]:
		var target := get_spell(str(target_id))

		if not target.is_empty():
			result.append(target)

	return result


static func can_evolve(
	source_id: String,
	target_id: String
) -> bool:

	var source := get_spell(source_id)

	if source.is_empty():
		return false

	return (
		target_id in source["evolves_to"]
		and SPELLS.has(target_id)
	)


static func get_evolution_parents(
	target_id: String
) -> Array[String]:

	var result: Array[String] = []

	for id in SPELLS.keys():
		var spell: Dictionary = SPELLS[id]

		if target_id in spell["evolves_to"]:
			result.append(str(id))

	return result
```

## 2. data/enemy_catalog.gd

通常敵3種＋ボス1体。属性・弱点・耐久力・ドロップ素材を定義します。

```gdscript
extends RefCounted

# GRIMOIRE Enemy Catalog v0.2
#
# weakness: elemental weakness
# model: procedural model identifier
# scale: uniform model scale multiplier
# drops.chance: probability from 0.0 to 1.0
#
# Each drop entry is rolled independently.

const ENEMIES: Dictionary = {

	# ==========================================
	# AREA 01
	# ==========================================

	"rock_golem": {
		"id": "rock_golem",
		"name": "岩塊ゴーレム",
		"max_hp": 78,
		"attack": 13,
		"defense": 8,
		"element": "earth",
		"weakness": "lightning",
		"model": "golem",
		"scale": 1.0,
		"drops": [
			{
				"material_id": "thunder_shard",
				"count": 2,
				"chance": 1.0
			},
			{
				"material_id": "mana_core",
				"count": 1,
				"chance": 1.0
			},
			{
				"material_id": "fire_crystal",
				"count": 1,
				"chance": 0.25
			}
		]
	},

	# ==========================================
	# AREA 02
	# ==========================================

	"ember_hound": {
		"id": "ember_hound",
		"name": "灼炎の魔獣",
		"max_hp": 64,
		"attack": 14,
		"defense": 4,
		"element": "fire",
		"weakness": "ice",
		"model": "ember_hound",
		"scale": 1.0,
		"drops": [
			{
				"material_id": "fire_crystal",
				"count": 2,
				"chance": 1.0
			},
			{
				"material_id": "mana_core",
				"count": 1,
				"chance": 1.0
			},
			{
				"material_id": "thunder_shard",
				"count": 1,
				"chance": 0.25
			}
		]
	},

	"frost_wisp": {
		"id": "frost_wisp",
		"name": "蒼晶の精霊",
		"max_hp": 92,
		"attack": 17,
		"defense": 7,
		"element": "ice",
		"weakness": "fire",
		"model": "frost_wisp",
		"scale": 1.15,
		"drops": [
			{
				"material_id": "ice_crystal",
				"count": 2,
				"chance": 1.0
			},
			{
				"material_id": "mana_core",
				"count": 1,
				"chance": 1.0
			},
			{
				"material_id": "fire_crystal",
				"count": 1,
				"chance": 0.25
			}
		]
	},

	# ==========================================
	# AREA 03 - BOSS
	# ==========================================

	"ancient_guardian": {
		"id": "ancient_guardian",
		"name": "古代魔導守護者",
		"max_hp": 270,
		"attack": 22,
		"defense": 12,
		"element": "earth",
		"weakness": "lightning",
		"model": "ancient_guardian",
		"scale": 2.2,
		"drops": [
			{
				"material_id": "ancient_seal",
				"count": 1,
				"chance": 1.0
			},
			{
				"material_id": "mana_core",
				"count": 2,
				"chance": 1.0
			},
			{
				"material_id": "fire_crystal",
				"count": 3,
				"chance": 1.0
			},
			{
				"material_id": "ice_crystal",
				"count": 3,
				"chance": 1.0
			},
			{
				"material_id": "thunder_shard",
				"count": 3,
				"chance": 1.0
			}
		]
	}
}


# ==========================================
# PUBLIC API
# ==========================================

static func has_enemy(id: String) -> bool:
	return ENEMIES.has(id)


static func get_enemy(id: String) -> Dictionary:
	if not ENEMIES.has(id):
		return {}

	var enemy: Dictionary = ENEMIES[id]
	return enemy.duplicate(true)


static func get_all_enemies() -> Array[Dictionary]:
	var result: Array[Dictionary] = []

	for id in ENEMIES.keys():
		result.append(get_enemy(str(id)))

	return result


static func is_boss(id: String) -> bool:
	return id == "ancient_guardian"


static func get_enemy_ids() -> Array[String]:
	var result: Array[String] = []

	for id in ENEMIES.keys():
		result.append(str(id))

	return result


# ==========================================
# DROP RESOLUTION
# ==========================================

static func roll_drops(
	enemy_id: String,
	rng: RandomNumberGenerator
) -> Array[Dictionary]:

	var result: Array[Dictionary] = []
	var enemy: Dictionary = get_enemy(enemy_id)

	if enemy.is_empty():
		return result

	for drop in enemy["drops"]:
		var chance: float = clampf(
			float(drop["chance"]),
			0.0,
			1.0
		)

		if chance <= 0.0:
			continue

		if chance >= 1.0 or rng.randf() < chance:
			result.append({
				"material_id": str(
					drop["material_id"]
				),
				"count": int(drop["count"])
			})

	return result
```

## 3. data/material_catalog.gd

素材は初期段階では5種類に限定します。素材の種類を増やすことより、何を入手すればどの魔法を作れるのかが明確であることを優先します。

```gdscript
extends RefCounted

# GRIMOIRE Material Catalog v0.2
#
# rarity:
# 1 = Common
# 2 = Uncommon
# 3 = Rare
# 4 = Epic
# 5 = Legendary

const MATERIALS: Dictionary = {

	"fire_crystal": {
		"id": "fire_crystal",
		"name": "炎の結晶",
		"element": "fire",
		"rarity": 2,
		"description":
			"炎の魔力が凝縮した赤い結晶。炎系魔法の錬成に使用する。"
	},

	"ice_crystal": {
		"id": "ice_crystal",
		"name": "氷の結晶",
		"element": "ice",
		"rarity": 2,
		"description":
			"溶けることのない蒼い結晶。氷系魔法の錬成に使用する。"
	},

	"thunder_shard": {
		"id": "thunder_shard",
		"name": "雷の欠片",
		"element": "lightning",
		"rarity": 2,
		"description":
			"内部に雷光を宿す鉱石の欠片。雷系魔法の錬成に使用する。"
	},

	"mana_core": {
		"id": "mana_core",
		"name": "魔力の核",
		"element": "neutral",
		"rarity": 3,
		"description":
			"魔物の体内で形成される魔力の結晶核。魔法進化の触媒となる。"
	},

	"ancient_seal": {
		"id": "ancient_seal",
		"name": "古代竜の刻印",
		"element": "neutral",
		"rarity": 5,
		"description":
			"失われた竜召喚術が刻まれた石板。最上位魔法の解放に必要となる。"
	}
}


const RARITY_NAMES: Dictionary = {
	1: "COMMON",
	2: "UNCOMMON",
	3: "RARE",
	4: "EPIC",
	5: "LEGENDARY"
}


const RARITY_COLORS: Dictionary = {
	1: "#C6CBD4",
	2: "#79D29B",
	3: "#69B5FF",
	4: "#C48CFF",
	5: "#FFD36A"
}


const ELEMENT_MATERIALS: Dictionary = {
	"fire": "fire_crystal",
	"ice": "ice_crystal",
	"lightning": "thunder_shard"
}


# ==========================================
# PUBLIC API
# ==========================================

static func has_material(id: String) -> bool:
	return MATERIALS.has(id)


static func get_material(id: String) -> Dictionary:
	if not MATERIALS.has(id):
		return {}

	var material: Dictionary = MATERIALS[id]
	return material.duplicate(true)


static func get_all_materials() -> Array[Dictionary]:
	var result: Array[Dictionary] = []

	for id in MATERIALS.keys():
		result.append(get_material(str(id)))

	return result


static func get_rarity_name(rarity: int) -> String:
	return str(
		RARITY_NAMES.get(rarity, "UNKNOWN")
	)


static func get_rarity_color(rarity: int) -> Color:
	var hex: String = str(
		RARITY_COLORS.get(rarity, "#FFFFFF")
	)

	return Color.html(hex)


static func get_element_material_id(
	element: String
) -> String:

	return str(
		ELEMENT_MATERIALS.get(element, "")
	)


static func empty_inventory() -> Dictionary:
	var result: Dictionary = {}

	for id in MATERIALS.keys():
		result[id] = 0

	return result


static func has_materials(
	inventory: Dictionary,
	requirements: Dictionary
) -> bool:

	for id in requirements.keys():
		if not MATERIALS.has(id):
			return false

		var amount: int = int(requirements[id])

		if amount < 0:
			return false

		if int(inventory.get(id, 0)) < amount:
			return false

	return true
```

## 4. 戦闘ルール仕様書｜BATTLE RULES v0.2

以下はbattle_rules.gdおよびbattle_view.gdを実装する際の共通仕様とします。

### 4-1. プレイヤー初期能力

| パラメータ | 初期値 |
|---|---|
| 最大HP | 120 |
| 最大MP | 80 |
| 通常攻撃威力 | 12 |
| 初期魔法 | 火球・氷槍・雷撃 |
| 防御時の被ダメージ | 50% |
| 防御時のMP回復 | 12 |

プレイヤーの最大HP・最大MPについては、戦闘開始引数に指定された値を正とする。上記は新規ゲーム時の推奨値。

### 4-2. 戦闘状態

```plaintext
BATTLE_ENTER
    ↓
PLAYER_SELECT
    ↓
PLAYER_CAST
    ↓
PLAYER_RESOLVE
    ↓
VICTORY CHECK
    ↓
ENEMY_CAST
    ↓
ENEMY_RESOLVE
    ↓
DEFEAT CHECK
    ↓
STATUS_RESOLVE
    ↓
VICTORY CHECK
    ↓
PLAYER_SELECT
```

演出中はコマンド入力を無効化する。ダメージ計算と演出を分離し、着弾時点で計算済みのダメージを反映する。

プレイヤーが敵を倒した場合、敵の反撃は発生しない。

### 4-3. 戦闘コマンド

| コマンド | 処理 |
|---|---|
| 攻撃 | 消費MPなしの無属性攻撃 |
| 魔法 | 登録済み魔法を選択して発動 |
| 防御 | 次の敵攻撃を50%軽減、MPを12回復 |
| 逃走 | 戦闘から離脱 |
| 魔導書 | 登録魔法・威力・消費MPの確認。ターン消費なし |

魔法選択画面を閉じただけではターンを消費しない。必要MPが不足している魔法は選択不可。

ボス戦を含めて逃走可能とする。逃走後に研究・回復・再挑戦できるようにする。

### 4-4. ダメージ計算式

魔法攻撃：

D=max(1,⌊P×E×S⌋−B)

| 変数 | 内容 |
|---|---|
| P | 魔法のpower |
| E | 属性倍率 |
| S | 状態異常による倍率 |
| B | 敵のdefense |
| D | 最終ダメージ |

属性倍率：

| 条件 | 倍率 |
|---|---|
| 敵の弱点属性 | 1.50 |
| 敵と同じ属性 | 0.75 |
| その他の属性 | 1.00 |
| 無属性 | 1.00 |

状態異常が存在しない場合、S＝1.00とする。

第2工程ではクリティカル、命中率、ダメージ乱数は導入しない。魔法の性能比較と自動検証を優先する。

参考実装式：

```gdscript
var element_multiplier: float = 1.0

if spell["element"] == enemy["weakness"]:
	element_multiplier = 1.5
elif spell["element"] == enemy["element"]:
	element_multiplier = 0.75

var damage: int = maxi(
	1,
	floori(
		float(spell["power"])
		* element_multiplier
		* status_multiplier
	) - int(enemy["defense"])
)
```

### 4-5. 魔法ごとの追加効果

現行のSpell辞書構造を変更しないため、初期段階では魔法IDに対応するルールとして管理する。

| 魔法 | 威力 | MP | 追加効果 |
|---|---|---|---|
| 火球 | 26 | 5 | なし |
| 爆炎弾 | 49 | 12 | なし |
| 灼熱領域 | 28 | 10 | 火傷：8ダメージ×2ターン |
| 炎竜召喚 | 98 | 26 | 火傷：10ダメージ×2ターン |
| 氷槍 | 24 | 4 | なし |
| 氷晶連槍 | 48 | 12 | 3連撃演出 |
| 絶氷結界 | 22 | 9 | 次の敵攻撃を60%軽減 |
| 極氷竜召喚 | 85 | 23 | 次の敵攻撃を50%軽減 |
| 雷撃 | 25 | 5 | なし |
| 連鎖雷 | 50 | 12 | 3連撃演出 |
| 雷神の刻印 | 30 | 10 | 次のプレイヤー攻撃倍率1.35 |
| 天雷竜召喚 | 92 | 25 | 次のプレイヤー攻撃倍率1.25 |

連撃魔法については、表記威力を合計威力とする。防御力の減算は合計ダメージに対して一度だけ適用し、演出時に分割表示する。

### 4-6. 状態異常管理

```gdscript
var battle_status: Dictionary = {
	"burn_damage": 0,
	"burn_turns": 0,
	"player_damage_reduction": 0.0,
	"enemy_exposed_multiplier": 1.0
}
```

火傷：

敵行動終了後に固定ダメージを与える。

発動ターンを含めて2回発生する。

属性倍率・防御力の影響を受けない。

重複加算せず、再付与で威力の大きい方を維持し、残り回数を2に戻す。

火傷で敵HPが0になった場合も勝利扱い。

防御効果：

次の敵攻撃1回に適用する。

重複加算せず、強い方を採用する。

適用後に消滅する。

刻印効果：

次のダメージを与えるプレイヤー行動に適用する。

発動した魔法自身には適用しない。

通常攻撃にも適用する。

重複乗算せず、強い方を採用する。

防御や魔導書閲覧では消費しない。

全状態異常は戦闘終了時に消去する。

### 4-7. 敵の攻撃

第2工程では敵の基本行動を通常攻撃に統一する。

D_enemy = max(1,⌊A(1−R)⌋)

A：敵のattack
R：プレイヤーの被ダメージ軽減率

| 敵 | 攻撃力 | HP | 弱点 |
|---|---|---|---|
| 岩塊ゴーレム | 13 | 78 | 雷 |
| 灼炎の魔獣 | 14 | 64 | 氷 |
| 蒼晶の精霊 | 17 | 92 | 炎 |
| 古代魔導守護者 | 22 | 270 | 雷 |

ボス固有行動や複数敵戦闘は、基本戦闘と魔法演出が成立した後に追加検討する。

### 4-8. MP管理・敗北・逃走

| 場面 | 処理 |
|---|---|
| 魔法使用 | 指定MPを消費 |
| 通常攻撃 | 消費なし |
| 防御 | MPを12回復。最大MPを超えない |
| 戦闘終了 | 残りHP・MPを探索へ引き継ぐ |
| 休息地点 | HP・MP全回復 |
| 敗北 | 入口または直近の休息地点に戻り、HP・MP全回復 |
| 逃走 | HP・MPを引き継いで遭遇地点の手前に戻る |

敗北時に登録済み魔法・素材を没収しない。探索時の休息地点は再利用可能とする。

敵との再接触による即時再戦を防止するため、逃走後は遭遇判定を一時無効化するか、Area3Dの外に移動させる。

### 4-9. 戦闘終了インターフェース

勝利時：

```gdscript
var battle_result: Dictionary = {
	"result": "victory",
	"player": {
		"hp": player_hp,
		"mp": player_mp
	},
	"gained_materials": gained_materials
}

battle_finished.emit(battle_result)
```

敗北時：

```gdscript
var battle_result: Dictionary = {
	"result": "defeat",
	"player": {
		"hp": 0,
		"mp": player_mp
	},
	"gained_materials": []
}

battle_finished.emit(battle_result)
```

逃走時：

```gdscript
var battle_result: Dictionary = {
	"result": "fled",
	"player": {
		"hp": player_hp,
		"mp": player_mp
	},
	"gained_materials": []
}

battle_finished.emit(battle_result)
```

ドロップ抽選は戦闘側で一度だけ行う。Main.apply_battle_result()では受け取った素材を加算するだけとし、再抽選しない。

勝利した場合のみ敵の討伐フラグを保存する。

## 5. 錬成・進化仕様の暫定確定案

第3工程との接続を考慮し、素材必要数を以下のように提案する。

| 進化段階 | 必要素材 |
|---|---|
| Tier 1 → Tier 2 | 対応属性素材×2、魔力の核×1 |
| Tier 2 → Tier 3 | 対応属性素材×3、魔力の核×2、古代竜の刻印×1 |

両方の中位魔法から最上位へ進化可能。進化前の魔法も消滅しない。

evolves_fromは表示用の代表的な進化元とし、実際の進化可否は進化元のevolves_toによって判定する。

命名時に変更するのは取得したSpell辞書のnameのみ。idは変更しない。これによって名前を変更しても戦闘効果や進化先が壊れない。

初期版では同じ魔法IDの重複登録を禁止する。

素材配置の必須条件

最初の岩塊ゴーレムから雷の欠片2個・魔力の核1個を確定入手する。

最初の錬成地点で、連鎖雷または雷神の刻印を作れる。

ボス討伐前に、最低1個の古代竜の刻印を探索報酬として取得可能にする。

クリア後は通常敵との再戦、ボスへの再挑戦などによって素材を再入手できるようにする。

進化先の選択によって攻略不能になることを防止する。

この条件を満たすため、宝箱の固定報酬と再戦仕様はMuse側で調整してください。

## 6. バランス検証用・期待値

以下は上記計算式による手計算の確認値であり、実際の自動テスト結果ではありません。

| 攻撃魔法 | 対象 | 期待ダメージ |
|---|---|---|
| 火球 | 岩塊ゴーレム | 18 |
| 雷撃 | 岩塊ゴーレム | 29 |
| 氷槍 | 灼炎の魔獣 | 32 |
| 火球 | 蒼晶の精霊 | 32 |
| 雷撃 | 古代魔導守護者 | 25 |
| 連鎖雷 | 古代魔導守護者 | 63 |
| 天雷竜召喚 | 古代魔導守護者 | 126 |

古代魔導守護者に対して、HP120・MP80から連鎖雷のみを使った場合の計算例。

初期魔法と進化魔法の比較
古代魔導守護者：HP270

雷撃

25 DMG

連鎖雷

63 DMG

天雷竜召喚

126 DMG

雷撃	撃破に11回必要
連鎖雷	撃破に5回必要
天雷竜召喚	撃破に3回必要

| ターン | 敵残りHP | プレイヤー残りHP | 残りMP |
|---|---|---|---|
| 開始 | 270 | 120 | 80 |
| 1 | 207 | 98 | 68 |
| 2 | 144 | 76 | 56 |
| 3 | 81 | 54 | 44 |
| 4 | 18 | 32 | 32 |
| 5 | 0 | 32 | 20 |

初期雷撃のみでは通常の攻撃交換で敗北する。一方、中位魔法に進化させることで勝利可能となる。

最上位魔法はボス攻略に必須とせず、さらなる成長や収集の目標として残す。

## 7. Museへの統合・検証指示

今回の納品ファイルは3本。戦闘ルールは上記テキスト仕様とする。battle_rules.gdの実行コードと魔法演出コードは今回の依頼範囲に含めていない。

統合時は以下を確認してください。

魔法が合計12種存在する。
初期魔法が3種登録される。
全進化先IDが存在する。
両方の中位魔法から最上位に進化可能。
敵が合計4種存在する。
全ドロップ素材IDが存在する。
弱点倍率・同属性耐性が正しく反映される。
MP不足で魔法が使用できない。
勝利後に敵が反撃しない。
敗北時に素材を取得しない。
ドロップの二重加算が発生しない。
戦闘演出中の連打でターンが重複しない。
進化済み魔法を保存・復元できる。

次の工程では戦闘演出を最優先する。 火球・氷槍・雷撃を発動した際に、色だけでなく形状・速度・着弾・音・カメラワークの違いが明確に伝わることを要求する。

数値バランスについては、現時点では暫定設計であり、全ビルドの有効性や実機性能を検証したものではありません。

===END===
