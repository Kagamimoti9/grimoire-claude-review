# GRIMOIRE 第1章 魔法FX不足一覧（ChatGPT企画室 回答 2026-12-06）

出典：企画室チャット相談（2026-12-06 04:46）。既存＝魔法12種×3工程36シート＋アイコン12＋汎用FX8。
不足は「発動後の世界の変化」と「発見・研究過程の演出」。追加候補35シート＋状態アイコン8種＋マップ静止差分5種（差分は座標ガイド付きで別発注）。

## A 魔法創造・魔導書（8）
- A01 craft_material_awaken 128px/8 P0
- A02 craft_convergence 256px/12 P0
- A03 craft_discovery 256px/12 P0
- A04 book_inscription 128px/8 P0（文字は描かない。名前はGodot表示＋金の光）
- A05 book_registration 256px/10 P0
- A06 book_page_turn 256px/8 P1
- A07 element_awaken 256px/8 P0
- A08 book_resonance 128px/8 P1

## B 状態・汎用戦闘（8）
- B01 status_burn_loop 128px/8 P0
- B02 status_seal_loop 128px/8 P0
- B03 status_barrier_loop 256px/8 P0
- B04 barrier_hit 256px/6 P1
- B05 barrier_break 256px/8 P1
- B06 heal_aura 128px/8 P0
- B07 mp_restore 128px/8 P1
- B08 guard_impact 128px/6 P1

## C 敵・守護者（6）
- C01 guardian_charge_loop 256px/8 P0
- C02 guardian_magic_shockwave 256px/12 P0
- C03 guardian_core_exposed 256px/8 P0
- C04 guardian_activate 256px/10 P1
- C05 guardian_shutdown 256px/10 P1
- C06 stone_fist_impact 256px/8 P1

## D 探索・ギミック（8）
- D01 field_freeze_spread 256px/12 P0
- D02 field_ice_path_loop 128px/8 P0
- D03 field_heat_activate 128px/8 P0
- D04 field_electric_activate 128px/8 P0
- D05 ancient_device_activate 256px/8 P0
- D06 sealed_door_resonance 256px/10 P0（封印は開けない。共鳴のみ＝伏線）
- D07 return_passage_unlock 256px/8 P1
- D08 material_harvest 128px/6 P1

## E シナリオ・生活魔法（5）
- E01 license_awarded 256px/10 P1
- E02 magic_photograph 256px/8 P1
- E03 living_magic_fire 128px/8 P2
- E04 magic_lamp_loop 128px/8 P2
- E05 recovery_device_loop 256px/8 P0

## 状態アイコン（8種、64×64透過＋横一列アトラス）
燃焼／刻印／結界／防御／魔力充填／核露出／HP回復／MP回復。文字・数字なし。

## マップ静止差分（別発注：対象マップのスクショ＋座標ガイド添付）
field_ice_path / field_bridge_deployed / device_active_overlay / return_passage_open / sealed_door_sigils

## 共通規格
横一列シート、RGBA透過、持続系はシームレスループ、単発系は発生→最大→消散。キャラ・背景・UI・文字を描かない。納品＝ZIP（craft/status/enemy/field/story/icons/previews）＋fx_manifest.json＋PROGRESS.md。制作順はP0→P1→P2。

最優先の4演出：初錬成／魔導書登録／守護者の魔導衝撃／水面凍結。
