#!/usr/bin/env python3
"""
Muse Animation Film Studio - Core Project, Timeline, Script Parser & Continuity Engine (MVP v1.0)
"""

import json
import os
import re
import zipfile
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Dict, Optional, Any


@dataclass
class DialogueLine:
    speaker: str
    text: str
    emotion: str = "calm"
    pace: str = "normal"          # slow | normal | fast | urgent
    volume: str = "medium"        # whisper | low | medium | loud | shout
    pause_before_ms: int = 200
    stress_words: List[str] = field(default_factory=list)
    acting_note: str = ""


@dataclass
class CameraKeyframe:
    time_range: str               # e.g. "00:00-00:08"
    movement: str                 # e.g. "Slow push-in from wide to medium-close"
    focus_target: str             # e.g. "Blue Whale Maid's trembling fingers"
    narrative_purpose: str        # e.g. "Establish spatial distance and hidden tension"


@dataclass
class ShotCard:
    shot_id: str
    scene_id: str
    shot_type: str                # LONG_TAKE | SHORT_CUT
    duration_sec: float
    production_mode: str          # AI_GEN | PROCEDURAL_2D | HYBRID
    shot_scale: str               # ECU | CU | MCU | MS | FS | WS | EWS
    camera_angle: str             # Eye-level | Low-angle | High-angle | Dutch | POV | OTS
    focal_length_mm: int
    camera_trajectory: List[CameraKeyframe] = field(default_factory=list)
    blocking: str = ""
    action: str = ""
    expression_and_gaze: str = ""
    vfx_signature: str = ""
    environment_motion: str = ""
    lighting: str = ""
    dialogues: List[DialogueLine] = field(default_factory=list)
    sfx: List[str] = field(default_factory=list)
    bgm_cue: str = "SILENCE"
    transition: str = "CUT"
    narrative_purpose: str = ""
    continuity_checks: List[str] = field(default_factory=list)
    status: str = "DRAFT"


@dataclass
class CharacterProfile:
    char_id: str
    is_reserved_slot: bool = False
    name: str = ""
    title: str = ""
    appearance: str = ""
    costume: str = ""
    age_band: str = ""
    personality: str = ""
    speech_style: str = ""
    goal: str = ""
    secret: str = ""
    ability_name: str = ""
    ability_rules: str = ""
    ability_limits: str = ""
    ability_cost: str = ""
    relationships: Dict[str, str] = field(default_factory=dict)
    first_appearance_scene: str = ""
    character_arc: str = ""
    visual_keywords: List[str] = field(default_factory=list)
    voice_keywords: List[str] = field(default_factory=list)


@dataclass
class SceneNode:
    scene_id: str
    act: int
    chapter: str
    title: str
    target_duration_sec: int
    location: str
    tone: str
    summary: str
    reserved_slot_hooks: List[str] = field(default_factory=list)
    shots: List[ShotCard] = field(default_factory=list)


class MuseStudioProject:
    def __init__(self, project_dir: str = "./project_data"):
        self.project_dir = project_dir
        self.project_file = os.path.join(project_dir, "project.json")
        self.data: Dict[str, Any] = {}

    def init_default_film(self) -> Dict[str, Any]:
        os.makedirs(self.project_dir, exist_ok=True)
        os.makedirs(os.path.join(self.project_dir, "renders"), exist_ok=True)

        bible = {
            "title": "潮汐回响：原初之环 (Tidal Echoes: The Primordial Ring)",
            "target_runtime_min": 60,
            "visual_style": "High-precision Japanese 2D/3D hybrid anime feature with tactile pencil cross-hatching, speed lines, and blue-violet high-contrast impact frames.",
            "world_lore": {
                "world_veins": "世界脉络：维持重力、深海压力与记忆结晶平衡的地脉网络。",
                "tidal_core": "潮汐核心：古代文明建造的脉络调节中枢（实为反向抽取封印装置）。",
                "primordial_ring": "原初之环：刻于核心深处的残缺古老符号，蓝鲸女仆曾于失忆前见过。",
                "first_tidal_fracture": "第一次潮汐断裂：古代文明为封印原初之环主动切断世界脉络引发的文明衰落。",
                "tidal_gauge_cost": "潮汐刻度代价：透支能力会导致身体局部结晶化或感官记忆剥离。"
            },
            "combat_doctrine": [
                "1. 建立规则 (Establish Rules)",
                "2. 观察试探 (Observe & Probe)",
                "3. 发现异常 (Spot Anomaly)",
                "4. 推理判断 (Deduce)",
                "5. 反制或误判 (Counter or Misjudge)",
                "6. 付出代价 (Pay Real Cost)",
                "7. 局势逆转 (Reversal)",
                "8. 改变关系/推动主线 (Shift Relationship)"
            ],
            "originality_guardrails": {
                "forbidden_ips": ["Jujutsu Kaisen", "JoJo's Bizarre Adventure"],
                "rule": "Strictly abstract structural inspiration only; zero borrowed terms, poses, characters, or compositions."
            }
        }

        characters = [
            asdict(CharacterProfile(
                char_id="CHAR_BLUE_WHALE_MAID",
                is_reserved_slot=False,
                name="蓝鲸女仆 (代号：潮汐守望者)",
                title="深渊执事",
                appearance="深海蓝长发，锐利冷冽的蓝紫色双眸，女仆头饰带有鲸尾鳍剪影元素，指尖常带水汽。",
                costume="深蓝与纯白高对比经典改良女仆装，袖口内侧绣有隐秘的古代潮汐徽记。",
                personality="表面克制、礼貌、冷静敏锐；实则背负失忆创伤，极度警惕他人窥探过去。",
                speech_style="敬语外壳下的冷峻锋芒，善用反问与短停顿施加心理压力。",
                goal="寻找《失落潮汐记录》，拼凑自身失落的记忆与第一次潮汐断裂真相。",
                secret="曾在第一次潮汐断裂现场见过完整的『原初之环』，自身即为古代封印的活体锚点之一。",
                ability_name="无尽蓝海 (Abyssal Resonance)",
                ability_rules="在半径30米潮湿或有液态水环境中建立『深海静压领域』，将声波振动转化为定向重力波与水压屏障，并读取水中记忆回响。",
                ability_limits="完全干燥环境或高频尖锐杂音会瞬间瓦解领域。",
                ability_cost="过度共鸣会触发自身『记忆闪回失控』，导致短暂身体僵直与感官剥离。",
                relationships={"CHAR_DRAGON_HORN_GIRL": "表面互利同盟，暗中互相戒备，后期生死与共的共犯"},
                first_appearance_scene="S01_AFTERMATH",
                character_arc="从隐瞒身份的孤独探寻者，成长为直面宿命罪责的守护者。",
                visual_keywords=["blue-violet eyes", "deep-sea blue hair", "maid headdress", "water pressure ripples", "pencil cross-hatching close-up"],
                voice_keywords=["composed", "cool alto", "measured cadence", "subtle vulnerability"]
            )),
            asdict(CharacterProfile(
                char_id="CHAR_DRAGON_HORN_GIRL",
                is_reserved_slot=False,
                name="白发龙角少女 (脉络寻源者)",
                title="晶格继承者",
                appearance="银白长发，额侧生有一对半透明结晶龙角（情绪波动或脉络过载时会泛起微光），琥珀与苍蓝异色瞳。",
                costume="轻便高机动旅者短外套，露背与肩部留有脉络传导纹路，方便龙角与大气共鸣。",
                personality="直率果决、行动力强、傲娇但重诺，战斗中拥有惊人的几何空间直觉。",
                speech_style="语速偏快、直击要点，习惯用空间与结构比喻思考问题。",
                goal="追踪『世界脉络』的真正源头，解除自身血脉中不断蔓延的结晶化诅咒。",
                secret="龙角实为古代文明锻造的『脉络共鸣钥匙』，过度使用会加速自身晶化。",
                ability_name="万象龙庭 (Sovereign Prism)",
                ability_rules="龙角暴露于空气且双足有支撑点时，将脉络能量具象为具备绝对几何边界的『晶格空间』，可偏转物理轨迹、折射光线与构筑立体牢笼。",
                ability_limits="必须严格遵循对称或黄金分割几何约束；双足离地或龙角受遮挡时构筑速度骤降。",
                ability_cost="核心几何节点一旦被击碎，整片晶格会向内坍缩反噬龙角，引发剧痛与脉络逆流。",
                relationships={"CHAR_BLUE_WHALE_MAID": "觉得对方神秘难测却在关键时刻愿意交出后背的搭档"},
                first_appearance_scene="S01_AFTERMATH",
                character_arc="从只为求生寻源的独行者，蜕变为甘愿自断龙角承担后果的决断者。",
                visual_keywords=["silver-white hair", "crystalline dragon horns", "geometric prism lattice", "dynamic perspective"],
                voice_keywords=["clear energetic mezzo", "sharp determination", "breathy pain under recoil"]
            ))
        ]

        for idx in range(1, 5):
            characters.append(asdict(CharacterProfile(
                char_id=f"NEW_CHARACTER_0{idx}",
                is_reserved_slot=True,
                name=f"[RESERVED_SLOT: NEW_CHARACTER_0{idx}]",
                title="[待用户补充设定]"
            )))

        scenes = [
            SceneNode("S01_AFTERMATH", 1, "第一篇章：海底遗迹", "潮汐核心余波与遗迹逃生", 300,
                      "崩塌中的古代海底潮汐核心大厅", "轻松冒险 × 紧张逃生",
                      "承接前作合力稳定潮汐核心，原初之环残影烙印在两人眼中。海水倒灌，两人配合突破崩塌通道。",
                      reserved_slot_hooks=[]),
            SceneNode("S02_BUOY_MARKET", 1, "第一篇章：海底遗迹", "浮标集市与临时契约", 360,
                      "海面浮标中继站·晴空栈桥", "轻松日常 × 暗流试探",
                      "两人休整进食并订立临时合作契约，明确各自目标。通过微表情与随身物品暗示双方秘密。",
                      reserved_slot_hooks=["NEW_CHARACTER_01 可选邂逅/情报贩子切入点"]),
            SceneNode("S03_FOG_HARBOR_DUEL", 1, "第一篇章：海底遗迹", "雾港截击：规则型推理首战", 300,
                      "浓雾笼罩的旧潮汐灯塔栈道", "冷峻智斗 × 漫画张力爆发",
                      "遭遇脉络猎人拦截。双主角通过观察雾气声波延迟识破敌人能力规则，利用无尽蓝海与万象龙庭完成反制。",
                      reserved_slot_hooks=[]),
            SceneNode("S04_SUNKEN_ARCHIVE", 2, "第二篇章：失落档案", "沉没图书馆与声呐机关", 420,
                      "深渊海沟·古代脉络档案馆", "悬疑探索 × 静谧压迫",
                      "潜入水下档案馆，利用声呐共鸣解开封印书库，寻得《失落潮汐记录》关键残卷。",
                      reserved_slot_hooks=["NEW_CHARACTER_02 可选档案馆守墓人/竞争者切入点"]),
            SceneNode("S05_FRACTURE_TRUTH", 2, "第二篇章：失落档案", "第一次潮汐断裂的真相", 420,
                      "档案馆中央全息水镜密室", "悬疑升级 × 信任裂痕",
                      "记录揭示第一次潮汐断裂是古代文明为封印原初之环而主动切断脉络，且封印需要蓝鲸一族作为活体锚点。",
                      reserved_slot_hooks=[]),
            SceneNode("S06_VEIN_CONFLICT", 3, "第三篇章：脉络之争", "理念决裂与脉络守卫伏击", 480,
                      "地脉裂谷·晶化珊瑚丛林", "高燃惨烈动作 × 情绪爆发",
                      "两人在『修复核心』与『切断源头』上爆发剧烈冲突。遭强敌伏击时，龙角少女强行超载万象龙庭护住女仆，左角出现裂痕。",
                      reserved_slot_hooks=["NEW_CHARACTER_03 可选第三方势力介入点"]),
            SceneNode("S07_CONFESSION_CLIFF", 3, "第三篇章：脉络之争", "断崖夜话：卸下伪装的坦白", 300,
                      "潮汐断崖避风石窟", "深沉情感沉淀 × 关系重塑",
                      "龙角少女脉络逆流高烧，蓝鲸女仆卸下完美女仆面具，坦白自己曾在失忆前见过原初之环。",
                      reserved_slot_hooks=[]),
            SceneNode("S08_SOURCE_SANCTUARY", 4, "第四篇章：原初之环", "强闯源头圣殿三重结界", 480,
                      "世界脉络源头·倒悬海底圣殿", "史诗压迫感 × 精密双人战术",
                      "潮汐核心倒计时暴走，海面掀起巨浪。两人背水一战，依靠完全信任突破圣殿防御。",
                      reserved_slot_hooks=["NEW_CHARACTER_04 可选圣殿守门人/宿敌对峙点"]),
            SceneNode("S09_PRIMORDIAL_REVERSAL", 4, "第四篇章：原初之环", "终局误判：原初之环的逆转", 330,
                      "原初之环核心祭坛", "极致戏剧张力 × 震撼反转",
                      "两人合力释放『无尽蓝海×万象龙庭』试图重写核心指令，却发现原初之环是反向抽取器——两人的共鸣恰好补全符号，亲手解开了深渊封印。",
                      reserved_slot_hooks=[]),
            SceneNode("S10_HEAVY_COST_EPILOGUE", 4, "第四篇章：原初之环", "沉重代价与新世界序幕", 210,
                      "海平面剧变后的新海岸悬崖", "悲壮余韵 × 宏大伏笔",
                      "封印碎裂，世界水位重塑。龙角少女自断半截晶角止住反噬，蓝鲸女仆失去共鸣资格。两人成为背负共同罪责的共犯，望向苏醒的深海巨影。",
                      reserved_slot_hooks=[])
        ]

        s01_shot = asdict(ShotCard(
            shot_id="S01_SH001",
            scene_id="S01_AFTERMATH",
            shot_type="LONG_TAKE",
            duration_sec=18.0,
            production_mode="HYBRID",
            shot_scale="WS -> MCU",
            camera_angle="Dynamic tracking",
            focal_length_mm=24,
            camera_trajectory=[
                CameraKeyframe("00:00-00:06", "宽景俯冲穿过崩塌的石柱群，展现潮汐核心大厅全貌", "中央发光的潮汐核心与原初之环残影", "建立灾难现场空间纵深与危机感"),
                CameraKeyframe("00:06-00:12", "贴地高速横移跟拍白发龙角少女跃过坠落巨石", "龙角少女足尖点地触发晶格落脚点", "展示『万象龙庭』需要支撑点的能力规则"),
                CameraKeyframe("00:12-00:18", "甩镜接蓝鲸女仆抬手展开水压屏障挡开碎石，推至双眼特写", "蓝鲸女仆瞳孔中倒映的原初之环符号", "埋下女仆认识该符号的核心悬念")
            ],
            blocking="龙角少女居前左侧高点突进，蓝鲸女仆居后右侧5米处控场殿后。",
            action="巨石砸落瞬间，龙角少女足尖轻点虚空生成六边形晶格踏板借力；蓝鲸女仆单手下压，水膜震荡弹开碎岩。",
            expression_and_gaze="龙角少女眼神锐利果断；蓝鲸女仆在瞥见核心符号时瞳孔骤缩0.5秒，随即恢复冷静。",
            vfx_signature="半透明棱镜晶格折射蓝紫微光 + 环形声波水压涟漪",
            environment_motion="海水从穹顶裂缝呈瀑布状灌入，气泡高速上涌。",
            lighting="核心幽蓝冷光与碎石摩擦火星形成强对比。",
            dialogues=[
                DialogueLine("白发龙角少女", "左边通道要塌了！别发呆，女仆！", "urgent", "fast", "loud", 100, ["左边", "别发呆"], "边跃起边回头喊话，带着喘息"),
                DialogueLine("蓝鲸女仆", "……请叫我执事即可。水压已为您铺好缓冲，请管好您的龙角。", "composed", "normal", "medium", 350, ["执事", "龙角"], "语气礼貌却刻意拉开距离，掩饰刚才的失神")
            ],
            sfx=["低频岩石崩裂轰鸣", "高频晶格凝结清脆音", "水压屏障低沉嗡鸣"],
            bgm_cue="急促弦乐脉冲切入，带深海声呐回响",
            transition="MATCH_CUT",
            narrative_purpose="开篇一镜到底确立双主角能力规则、空间配合与表面客套下的戒备关系。",
            continuity_checks=["女仆装袖口完好无破损", "龙角少女双角完整发光", "核心符号仅显示残缺3/4环"]
        ))

        s03_shot_ecu = asdict(ShotCard(
            shot_id="S03_SH008",
            scene_id="S03_FOG_HARBOR_DUEL",
            shot_type="SHORT_CUT",
            duration_sec=3.5,
            production_mode="PROCEDURAL_2D",
            shot_scale="ECU",
            camera_angle="Dutch low-angle",
            focal_length_mm=18,
            blocking="蓝鲸女仆右前倾突进，右手五指张开直伸向镜头前端。",
            action="能力『无尽蓝海』逆向超频发动，指尖引爆雾气中的声呐共振。",
            expression_and_gaze="眉眼极具压迫感，咬紧牙关，冷汗沿脸颊滑落，蓝紫瞳孔高光锐利如刀。",
            vfx_signature="粗粝铅笔排线阴影、高对比蓝紫色调、向镜头中心汇聚的漫画速度线与手部夸张透视",
            environment_motion="浓雾瞬间被真空抽离成放射状气浪。",
            lighting="极高对比度单侧强光，背景完全抽象化为黑白蓝三色冲击线。",
            dialogues=[
                DialogueLine("蓝鲸女仆", "你的声音……慢了零点三秒！", "fierce", "fast", "shout", 50, ["声音", "零点三秒"], "推理识破敌人规则后的凌厉反击")
            ],
            sfx=["尖锐声呐爆鸣", "空气被抽空的爆裂声"],
            bgm_cue="SILENCE",
            transition="IMPACT_FLASH",
            narrative_purpose="全片标志性漫画张力特写镜头，体现规则型战斗推理反制的高潮瞬间。",
            continuity_checks=["特写后下一镜必须切回全景交代敌人被震飞的空间位置", "女仆右手无武器，仅水汽缠绕"]
        ))

        s03_shot_ws = asdict(ShotCard(
            shot_id="S03_SH009",
            scene_id="S03_FOG_HARBOR_DUEL",
            shot_type="SHORT_CUT",
            duration_sec=4.0,
            production_mode="HYBRID",
            shot_scale="WS",
            camera_angle="High-angle",
            focal_length_mm=28,
            blocking="蓝鲸女仆立于栈桥中央水洼，脉络猎人被气浪震退12米撞碎木栏。",
            action="定向声呐重力波命中猎人胸甲，浓雾被一扫而空，暴露出灯塔全景。",
            expression_and_gaze="女仆保持伸手姿态喘息，眼神锁定敌方落点；猎人惊愕低头看裂开的护甲。",
            vfx_signature="环形水波冲击扩散 + 晶格折射余辉",
            environment_motion="海浪拍击栈桥，雾气向四周翻滚散开。",
            lighting="灯塔冷白探照灯刺破海雾。",
            dialogues=[],
            sfx=["木栏断裂声", "重物滑行摩擦声", "海浪拍岸声"],
            bgm_cue="低音铜管重击落点",
            transition="CUT",
            narrative_purpose="遵循战斗镜头法则：极近景特写后立即切回全景交代空间距离与动作因果。",
            continuity_checks=["与S03_SH008伸手方向一致", "灯塔位于画面右后方"]
        ))

        scenes[0].shots = [ShotCard(**s01_shot)]
        scenes[2].shots = [ShotCard(**s03_shot_ecu), ShotCard(**s03_shot_ws)]

        self.data = {
            "meta": {
                "project_name": "Muse_Tidal_Echoes_60min",
                "version": "1.0.0-MVP",
                "created_at": datetime.now().isoformat(),
                "total_target_sec": 3600,
                "runtime_environment": {
                    "python_engine": "Implemented",
                    "procedural_2d_fx": "Implemented",
                    "mobile_web_studio": "Implemented",
                    "image_generation": "External Service Callable",
                    "external_video_tts_api": "Requires User Config",
                    "local_ffmpeg_blender": "Not Supported in Sandbox (Browser WebCodecs fallback active)"
                }
            },
            "movie_bible": bible,
            "characters": characters,
            "scenes": [asdict(sc) for sc in scenes]
        }
        self.save()
        return self.data

    def save(self) -> None:
        os.makedirs(self.project_dir, exist_ok=True)
        with open(self.project_file, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def load(self) -> Dict[str, Any]:
        with open(self.project_file, "r", encoding="utf-8") as f:
            self.data = json.load(f)
        return self.data

    def parse_script_block(self, scene_id: str, raw_script: str) -> List[Dict[str, Any]]:
        target_scene = next((s for s in self.data.get("scenes", []) if s["scene_id"] == scene_id), None)
        if not target_scene:
            raise ValueError(f"Scene '{scene_id}' not found.")

        new_shots = []
        current_shot: Optional[Dict[str, Any]] = None
        shot_counter = len(target_scene["shots"]) + 1

        header_re = re.compile(r"^\[(LONG_TAKE|SHORT_CUT)\|(\d+(?:\.\d+)?)s\|([^|\]]+)\|([^\]]+)\]\s*(.+)$")
        dial_re = re.compile(r"^@([^(]+)\(([^,]+),\s*([^)]+)\):\s*(.+)$")

        for line in raw_script.strip().splitlines():
            line = line.strip()
            if not line:
                continue
            m_head = header_re.match(line)
            if m_head:
                if current_shot:
                    new_shots.append(current_shot)
                stype, dur, scale, mode, action = m_head.groups()
                sid = f"{scene_id}_SH{shot_counter:03d}"
                shot_counter += 1
                current_shot = asdict(ShotCard(
                    shot_id=sid,
                    scene_id=scene_id,
                    shot_type=stype,
                    duration_sec=float(dur),
                    production_mode=mode,
                    shot_scale=scale,
                    camera_angle="Eye-level",
                    focal_length_mm=35 if stype == "SHORT_CUT" else 24,
                    action=action,
                    narrative_purpose="Parsed from screenplay block",
                    continuity_checks=["Verify character costume state", "Verify 180-degree spatial line"]
                ))
                if stype == "LONG_TAKE":
                    current_shot["camera_trajectory"] = [
                        asdict(CameraKeyframe(f"00:00-00:{int(float(dur)):02d}", "Continuous choreographed camera move", "Primary active speaker", "Maintain spatial continuity"))
                    ]
                continue

            m_dial = dial_re.match(line)
            if m_dial and current_shot:
                spk, emo, pace, txt = m_dial.groups()
                current_shot["dialogues"].append(asdict(DialogueLine(
                    speaker=spk.strip(),
                    text=txt.strip(),
                    emotion=emo.strip(),
                    pace=pace.strip()
                )))

        if current_shot:
            new_shots.append(current_shot)

        target_scene["shots"].extend(new_shots)
        self.save()
        return new_shots

    def run_continuity_audit(self) -> Dict[str, Any]:
        warnings = []
        passed = []
        total_scene_target = 0
        total_shots = 0

        for sc in self.data.get("scenes", []):
            total_scene_target += sc.get("target_duration_sec", 0)
            shots = sc.get("shots", [])
            total_shots += len(shots)

            for idx, sh in enumerate(shots):
                if sh["shot_type"] == "LONG_TAKE" and not sh.get("camera_trajectory"):
                    warnings.append(f"[{sh['shot_id']}] 长镜头缺少按时间标记的 camera_trajectory 轨迹说明。")
                else:
                    passed.append(f"[{sh['shot_id']}] 镜头类型与轨迹参数完整。")

                if sh["shot_scale"] in ("ECU", "CU"):
                    next_sh = shots[idx + 1] if idx + 1 < len(shots) else None
                    if not next_sh or next_sh["shot_scale"] in ("ECU", "CU"):
                        warnings.append(f"[{sh['shot_id']}] 极近景/特写后缺少切回全景/中景的空间交代镜头。")

        unfilled = [c["char_id"] for c in self.data.get("characters", []) if c.get("is_reserved_slot")]
        passed.append(f"预留角色空位保护正常：当前未填充空位 {len(unfilled)} 个 ({', '.join(unfilled)})。")

        return {
            "audit_timestamp": datetime.now().isoformat(),
            "planned_total_minutes": round(total_scene_target / 60.0, 2),
            "storyboarded_shots_count": total_shots,
            "passed_checks": passed,
            "warnings": warnings,
            "overall_health": "PASS_WITH_NOTES" if warnings else "PASS"
        }
