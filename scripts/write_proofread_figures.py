#!/usr/bin/env python3
"""Write image-verified figure drafts into raw/figures."""

from __future__ import annotations

import json
from pathlib import Path

BOOK = Path(__file__).resolve().parents[1]
FIGS = BOOK / "raw" / "figures"
CORR = FIGS / "corrections.json"
SPIDER = FIGS / "essay12-spider.json"
SLIDES = FIGS / "essay03-06-slides.json"
E14 = FIGS / "essay14-001-080.json"

LOGO = "BASIC\nGOETIAN\nGRAMMAR\nngu ngei phin in\nngu ngei cin zy faq\nngu ngei ki tsu ngei faq"

POEM_12004 = """流沙畫
waon zy ka li sy ka leu le zy
往 時 zy ka li 水 ka 流 le zy
（从过去的岁月里如水一般流来的是）
kih da ciau min zen kuaon keh wu he
介 埭 叫 名 辰 光 keh 河 海，
（那条名为时间的长河）
na ka ya fe din loh ih shih le
介 埭 辰 光 fe 停 loh 一 歇 le。
（它不管怎样也不会为你停留片刻）
shin li hae seh shian chi ho keh na le
心 里 hae 設 想 chi ho keh 乃 來，
（在心中曾设想好的未来）
ze ka bie teh tan the
船 ka 便 teh 打 灘。
（像船一样只能搁浅在河岸）
zen kuaon leu theh keh su ze
辰 光 流 theh keh 所 在，
（时间流逝的那些地方）
zy ciau min ci zan keh so moh
是 叫 名 記 場 keh 沙 漠，
（是名为记忆的沙漠）
sy ih toh ya m peh thin loh
水 一 滴 ya 無 peh 停 loh。
（没有剩下一滴水）
koh loh teh ngo gheu zah leh ho
擱 loh teh 我 候 zah leh ho。
（却剩下我独自一人在等待）
ih mo seh keh sy ka daon wu
一 碼 色 keh 世 界 daon wu，
（在这个单色的世界里）
tsen sae gho li cheu laon ton ae koh
春 分 夏 li 秋 laon 冬 晏 koh，
（春夏秋冬）
m peh teh pie ho
無 peh teh 變 化。
（没有了变化）
fon tsy chi i tsy loh
風 吹 tsy chi tsy loh，
（随着风起风落的是）
ci zan keh shih lih kuah shu so
記 場 keh 屑 粒 kuah 河 沙，
（记忆的碎片那些沙砾）
leu so gho tsu teh ih foh
流 沙 畫 tsu teh 一 幅。
（用它们做成了一副流沙画）
tsen sae gho li cheu laon ton ae koh
春 分 夏 li 秋 laon 冬 晏 koh，
（春夏秋冬）
nih tsoh ze zon foh
日 逐 寻 重 複，
（重复着每一天）
zah deu ka lih chi ho
石 deu ka 立 chi ho。
（像石头一样站着）
m ka m su khe tse khe tah keh ngo
無 衣 無 數 看 khe tse 看 tah keh 我，
（不知不觉中反复看着沙画的我）
khae teh so ka shin daon wu koh zah thon
嵌 teh 沙 ka 心 daon wu 覺 zah 痛。
（心如渗进了沙壳感觉到了疼痛）
we tse veh le keh zen kuaon she
回 轉 tse veh le keh 辰 光 she，
（无法倒流的时间啊）
mon khon tih tau keh ci zan she
夢 空 khon tih tau keh 記 場 she，
（虚幻反复的记忆啊）
kau sen khu keh sy ka daon wu
交 身 khu keh 世 界 daon wu，
（在它们擦肩而过的世界里）
feh zen gho ku ih ci tse we li
弗 曾 話 ku 一 句 tse 再 会 li，
（尚未说过一句再见）
shian leu lau zen kuaon
想 留 lau 辰 光，
（想留住时间）
bie leu loh teh ci i
便 留 loh teh 記 i。
（却只留住了记忆）
ci zan keh shih lih kuah shu so
記 場 keh 屑 粒 kuah 河 沙，
（用记忆的碎片那些沙砾）
leu so gho tsu teh ih foh
流 沙 畫 tsu teh 一 幅。
（做成了一副流沙画）
tsen sae gho li cheu laon ton ae koh
春 分 夏 li 秋 laon 冬 晏 koh，
（春夏秋冬）
zen khuen len tse le
晨 昏 輪 轉 le，
（日夜轮回）
khe li leh ho keh so
坎 li leh ho keh 沙，
（仍在不断掉落的沙）
feh zen sau theh feh zen tu chi le
弗 曾 少 theh 弗 曾 多 chi le，
（没有变少也没有变多）
shih shih lih lih so moh nae gho tsheh le
屑 屑 粒 粒 沙 漠 nae 畫 tsheh le。
（点点滴滴地描绘出沙漠）
kuah ci i mon ci veh le meh zy
之 記 i 忘 記 veh le meh zy，
（既然无法忘记那些记忆）
zieu zeh ka ci lau loh chi
就 是 ka 記 lau loh chi，
（那就这样记住下去）
leh nih li keh lian deu li
leh 日 里 keh 亮 deu li，
（在白天的光明中）
leh ya li keh e deu li
leh 夜 里 keh 暗 deu li。
（也在夜晚的黑暗中）"""

SPIDER_PAGES = {
    "11/004": """層 li khe leq。水晶 gheq 碧波光清 gheq 水面
li leq li leq 印出 li li leq li zy，三惡道 li
li 塊冥河罗 laq 刀山劍樹 li 光影 khe。
乃 leq，一個叫「犍陀多」li 男郎家
gheq li 第十八層地獄 gheq leq，要在外 laq
罪人之一道 leq li leq 受罪 li 形景，li
菩薩 li 眼目前罗洇開出 li gheq khe leq。gheq
個犍陀多我 zy leq zy 一個殺人放火
項項 leq 做 gheq li leq gheq 賊罗罗，好事體
deu zy chi deu 伊做 gheq 一樁 li leq。話 gheq li
zy 一卯 zy，犍陀多 deu li 一片大樹蓬
li leq 走 gheq leq，齊巧 li 路旁 li leq 一隻
結蛛 deu 爬 gheq leq。zy 伊腳 leq 爬起 li li
想 leq 踏殺 gheq 只結蛛 gheq li leq li 辰光
霎驀罗 gheq leq gheq 想 gheq zy li leq：「deu li 旁
deu li 旁，結蛛 deu 小 zy 小 li laq，命 chi leq
一條命 li leq khe，特為 zy 踏 leq 殺 leq，總
歸 li 罪過 li khe。」末之 li 犍陀多 deu 無
deu 踏罗 gheq，li gheq 只結蛛饒 li 一條命
li leq。""",
    "12/006": """結蛛弐絲
一日，釋迦菩薩 gheq 一家要 chi 極樂世界
界 chi 蓮花池 li zy 僮 zy gheq 超白相 gheq
leq。池 gheq leq 蓮花 gheq 開 gheq leq。朵朵玉
gheq 雪雪白，聞 gheq li 水香 li li khe。chi 辰
光，極樂世界 li zy laq laq gheq 空早光景 khe。
leq。
歇 chi 一辰，菩薩 khe 池旁 li zy 停登
gheq leq chi，望 chi 水面高 li 鋪開 gheq leq。laq
蓮花葉 deu leq gheq，野眼 gheq 看 chi 一記 chi，
奇逢 gheq 見 chi 十八層地獄 chi 著底 chi""",
    "12/007": """層 li khe leq。水晶 gheq 碧波光清 gheq 水面
li leq li leq 印出 li li leq li zy，三惡道 li
li 塊冥河罗 laq 刀山劍樹 li 光影 khe。
乃 leq，一個叫「犍陀多」li 男郎家
gheq li 第十八層地獄 gheq leq，要在外 laq
罪人之一道 leq li leq 受罪 li 形景，li
菩薩 li 眼目前罗洇開出 li gheq khe leq。gheq
個犍陀多我 zy leq zy 一個殺人放火
項項 leq 做 gheq li leq gheq 賊罗罗，好事體
deu zy chi deu 伊做 gheq 一樁 li leq。話 gheq li
zy 一卯 zy，犍陀多 deu li 一片大樹蓬
li leq 走 gheq leq，齊巧 li 路旁 li leq 一隻
結蛛 deu 爬 gheq leq。zy 伊腳 leq 爬起 li li
想 leq 踏殺 gheq 只結蛛 gheq li leq li 辰光
霎驀罗 gheq leq gheq 想 gheq zy li leq：「deu li 旁
deu li 旁，結蛛 deu 小 zy 小 li laq，命 chi leq
一條命 li leq khe，特為 zy 踏 leq 殺 leq，總
歸 li 罪過 li khe。」末之 li 犍陀多 deu 無
deu 踏罗 gheq，li gheq 只結蛛饒 li 一條命
li leq。""",
    "12/008": """菩薩 deu 見 li 地獄 gheq leq li 樣 zy，記
gheq 犍陀多 deu li 曾殺生 gheq leq li 椿事
體 li li khe leq。li 椿事體 gheq 小 zy 小 li
li，菩薩為 zy 補報伊 li 良心 leq，chi
zy 打帳 li 伊救出 li gheq khe leq。好 li zy，
翡翠 deu 綠之蓮花葉 gheq leq 時巧 gheq 一隻
結蛛 deu li leq 結網 khe。leq 菩薩 deu 結蛛 li
絡網銀絲 leq 輕輕 deu 古掐 li 一橛 deu
li，khe leq gheq 開根絡網銀絲 li 玉 gheq deu 白之
蓮花 leq gheq 穿 zy 過 gheq，直 deu 隴侗 gheq 古朝
li 地獄 li 頂深 li 允縋 zy 落 gheq li khe leq。
◇◆◇
地獄 li 頂頂下 gheq li 血池 gheq leq，犍陀
多 deu 余 li 余 gheq li 沉 gheq deu li 古，罗之
罪人之一道 leq li leq 受罪 khe leq。地獄 gheq
leq 之之所在 li zy 暗昧 deu 并 li，有常
時 gheq 覺 leq leq 道 zy 何 leq gheq 暗罗 li 蕩
蕩動 li khe，deu deu zy 之駭人倒怪 li 刀山
劍樹 khe。耳朵 leq 豎 gheq li 聽聽看 leq，像""",
    "12/009": """為 zy li 一壙墳墩 gheq li leq li gheq deu
惜 gheq khe，有常時 li 靜角落 li 聽 gheq li leq
gheq chi zy，之罪人之 leq leq deu deu gheq 古 li leq
歎死氣 gheq 聲音 khe。墜落 li li gheq laq gheq leq
之人之 gheq，各式各樣 gheq 冥法 gheq 苦 deu chi zy
吃遍 li leq gheq khe，哀痛 gheq 并哭一聲 gheq 氣
力 chi 無 leq li leq。gheq khe。gheq deu，賊 deu deu 犍
陀多 deu 終 gheq chi 便 gheq 登 li 血池 li leq
血水 leq 咽記咽記 gheq khe，像為 zy 一隻
死快 gheq leq gheq 青殼 gheq deu li gheq khe，徑樣 deu
li 離命 li leq。
懵众 li 犍陀多 deu 頭仑仰起 gheq li
朝 li 暗墨 deu 众 gheq 天頂心 leq 允望 li gheq
賊見 gheq 一根絡網銀絲 li leq 縋 deu gheq khe
leq。黝黝黝 leq 允微細一根絲 deu 亮記
隱記 gheq khe，像之倘恐 leq 人看見 deu li
gheq，deu deu deu deu gheq 古伸到 gheq li 犍陀多 gheq
頭高 deu gheq khe leq。犍陀多 deu 見 gheq gheq 根
絡網銀絲，手拍 zy li gheq，有心想 gheq khe leq。""",
    "12/010": """倘 khe gheq 根絲 leq 把 li gheq li 爬上 li gheq，
gheq 灘苦海 leq 允 leq leq li 逃 gheq 出 gheq khe，
運道 gheq 允極樂世界 leq 允 chi 逸 gheq 進 li
khe，乃朝後好免 gheq 再 gheq 登 li 針山
罗血池 gheq 之吃苦 deu li khe。
li gheq 想 gheq khe leq gheq，犍陀多 deu li li
gheq 根絲 leq 把緊 gheq li，半死命 li 朝 li
天頂心 leq 允支 tsy 支 tsy gheq 古爬 tsy li gheq
khe leq。犍陀多 deu 本生 li 原 zy 賊 deu deu
khe leq deu，老早罗 gheq 種生活 zy 爬順當 li
leq gheq khe。
leq 過，地獄 deu 極樂遠開 li 千萬里
chi 弗 gheq li leq，犍陀多 deu 再 gheq leq gheq gheq
古心焦 li 躁，地獄 leq 允逃出 gheq chi leq
zy 省力 gheq 事體 khe leq。爬 gheq 一晌，犍
陀多 deu 就 gheq 軟腳蟹 leq gheq 精思缺力 gheq
khe，一旁旁 chi zy 蹬 leq 動 li leq gheq khe。急
急 deu deu li 伊便 deu 停 li deu 歇歇力先。""",
    "12/011": """开 khe，懸空沈蕩 li 絡網銀絲 leq 把緊 gheq
gheq，朝 li 下 li leq 看 li khe leq。
好 gheq leq zy li 之白白力力 gheq 古難為
自家 gheq 氣力 khe leq，頭卯 tsy 自家墜 li
gheq leq gheq gheq 血池乃 chi zy 烏漆 deu li
看 li gheq 見 gheq khe，看 li gheq 寒毛 gheq gheq 之針
山乃 chi zy 腳板 li leq 遠開 li li gheq li
gheq leq gheq khe。照 gheq gheq 種 gheq li 爬上 li gheq，
地獄 leq 允逃出 li chi zy 作興 gheq 允。犍
陀多 deu 兩隻手 gheq 繞 li gheq 絡網銀絲 gheq，
leq 道幾年 leq 曾笑 gheq li leq gheq 伊笑 tsy
li gheq leq：「天開眼 gheq khe！天開眼 gheq khe！」
leq 過，zy 伊 deu gheq 下 li leq 看 gheq 一記 li
絡網銀絲 gheq 末梢 deu，罗 li li 之罪人 gheq
眾過 gheq gheq khe leq，螞蟻 li 之之之之 gheq
告跟 li 自家 gheq 身後 deu li leq 爬上 gheq gheq
khe leq。見 gheq gheq 種光景 gheq，犍陀多 deu khe
驚 khe 怕 khe，兩眼地牌 li leq 呆木支支
gheq 長遠一晌 li leq。gheq 開開細一根
絲網絲 gheq，自家一家 deu gheq 份量 chi 弗""",
    "12/012": """定衡 gheq 牢 li leq，长 leq 多 gheq 人 leq leq gheq
撑 gheq 劣 khe li gheq？萬一半 li gheq 允 li gheq
之 li 斷 gheq 允，chi zy 要 另 另 另 gheq 一記
地獄巴允損劣轉 li khe li，枉空 zy 吾
gheq gheq 磨神思 gheq leq gheq 爬到 gheq gheq 之 khe
li。gheq gheq zy，渾 gheq khe！号 li li li 想
gheq leq gheq 辰光，鋤 li 鋤 li 之罪人 之黑
gheq 墨之 gheq 血池 li leq 爬出 gheq li leq gheq，gheq
亡早亡 gheq 吾儕 gheq 把 li gheq leq 根隱隱
亮亮 gheq 絡網銀絲，密密棚棚 gheq 發懵 li
gheq 排一排二二 gheq 吾 li leq 爬上 gheq gheq khe leq。
乃再 leq 設法 gheq 擺平伊 gheq zy，leq 根絡
網銀絲 gheq 早 li 另 gheq khe li，自
家 chi 另另跌劣轉地獄巴允 khe li。
乃 gheq，犍陀多 li leq 受 gheq 吾喊 zy li 并
leq……chi，幫罪人劣聽 gheq！leq 根絲
網絲 zy laq laq gheq，zy 何人話 gheq zy leq 好
爬上 gheq gheq gheq？li leq，号 li！「
前之 li gheq 句說話 leq 話出 gheq，後之
li 頭卯 tsy 好 li gheq gheq gheq leq gheq 絲網絲""",
    "12/013": """「leq 記 gheq 犍陀多 li 手把 li li leq
gheq 所在巴允斷 gheq gheq khe leq。乃 zy 犍陀
多 li 撑 leq li gheq khe leq，旋螺陀命 gheq 允 允
允 允 gheq 吾打轉罗 gheq khe leq，一來 gheq deu li
zy 伊就 gheq 另另另記 gheq 落 li 暗昧 li
眾巴允 li gheq khe leq。
乃 gheq，便 gheq gheq 根絡網銀絲 li 依先
li li leq 隱隱亮亮 gheq leq gheq，半長弗長 gheq
leq gheq li 弗見星弗見月 gheq 天頂心 leq 允
拖劣 li leq。
◇◆◇
釋迦菩薩 li 池劣 leq 允立 li leq，gheq 椿
事體 gheq 前前後後 leq 看清爽 li leq。末之
gheq 犍陀多 li 眼睛一霎 li 就 gheq 石 deu
leq gheq 吾墜 li 地獄 gheq 血池 leq 允 li gheq
辰光，菩薩 gheq 面孔 leq 露出 gheq 難過 gheq
面風，khe gheq 超 li gheq gheq khe leq。犍陀多 li
一心 leq 允 li 想 gheq leq 自家苦海 leq 允
逃出 gheq gheq khe leq 劣，一些些 gheq 慈悲心腸
chi 風 gheq li leq gheq khe，地獄 leq 允慣劣轉 li""",
    "12/014": """gheq chi zy 伊門份 gheq 報應 khe。菩薩看
gheq leq，犍陀多 gheq 做品 chi zy 推板過 deu
gheq khe leq。
leq 過，極樂蓮池 li leq 之蓮花 吾 zy leq
會 gheq 搭 li gheq 種事體 li gheq khe。吾 gheq li
白之蓮花之菩薩 gheq 腳旁畔 leq 允
開 li leq，輕輕吾，役 gheq 一記，聞 li gheq
水香 leq leq khe。gheq 辰光，極樂世界 leq 允兒
兒 li 日晝光景 khe leq。""",
}


def dump(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    corr = json.loads(CORR.read_text(encoding="utf-8"))

    corr["01/001"] = {
        "layout": "scan",
        "text": "Anno 1600. Van 3 Ianuarii\nIanuarius habet dies XXXI.\nOctober habet dies XXXI.",
    }
    corr["01/002"] = {
        "layout": "scan",
        "text": (
            "Regno\nRegnabo\nRegnavi\nSum sine regno\n"
            "BIBLIOTHECA REGIA MONACENSIS\n"
            "FORTUNA IMPERATRIX MUNDI\n"
            "O Fortuna velut luna statu variabilis,\n"
            "semper crescis aut decrescis;\n"
            "vita detestabilis nunc obdurat et tunc curat\n"
            "ludo mentis aciem, egestatem, potestatem\n"
            "dissolvit ut glaciem.\n"
            "Sors immanis et inanis, rota tu volubilis,\n"
            "status malus, vana salus semper dissolubilis,\n"
            "obumbrata et velata michi quoque niteris;\n"
            "nunc per ludum dorsum nudum fero tui sceleris.\n"
            "Sors salutis et virtutis michi nunc contraria,\n"
            "est affectus et defectus semper in angaria.\n"
            "Hac in hora sine mora cordis pulsum tangite;\n"
            "quod per sortem sternit fortem, mecum omnes plangite!"
        ),
    }
    corr["01/004"] = {
        "layout": "plain",
        "text": "JUSTUS GEORGIUS SCHOTTELIUS D.\nCONSILIARIUS GUELPHICUS AULICUS ET\nCONSISTORIALIS.",
    }

    for key in ("02/001", "03/001", "05/001", "06/001"):
        corr[key] = {"layout": "plain", "text": LOGO}

    corr["02/002"] = {
        "layout": "chart",
        "text": (
            "吳語形容詞程度級\n"
            "y 主觀感受\n過度級\n適度級\n"
            "形容詞生動形式\n"
            "x 強度\n弱級\n原型\n強級\n極度級\n"
            "z 參照物\n比較級\n頂級"
        ),
    }
    corr["02/003"] = {
        "layout": "chart",
        "text": (
            "吳語拼音\n詞根＋吳小字（原漢字）\nX 強度\n"
            "弱級：詞根＋shi shi（兮兮）／sy sy（兮兮）後置；yu'ngae（有限）＋詞根 前置\n"
            "原型：單字詞根一般不加；詞根＋shian（相）；詞根＋nen（然）\n"
            "強級：詞根＋le shi（來兮）北吳；詞根＋shie（顯）南吳\n"
            "極度級：詞根＋seq shi（煞兮）北吳；詞根＋man（蠻）南吳\n"
            "範例 罪過\n"
            "弱級：罪過＋shi shi／sy sy；yu'ngae＋罪過\n"
            "原型：單字詞根一般不加；罪過＋shian；罪過＋nen\n"
            "強級：罪過＋le shi；罪過＋shie\n"
            "極度級：罪過＋seq shi；罪過＋man"
        ),
    }
    corr["02/004"] = {
        "layout": "chart",
        "text": (
            "吳語拼音\n詞根＋吳小字（原漢字）\ny 主觀感受\n"
            "原型：單字詞根一般不加；詞根＋shian（相）；詞根＋nen（然）\n"
            "適度級：詞根＋u le（平平）\n"
            "過度級：詞根＋ku deu（過頭）\n"
            "範例 黑\n原型：黑\n適度級：黑＋u le\n過度級：黑＋ku deu"
        ),
    }
    corr["02/005"] = {
        "layout": "chart",
        "text": (
            "吳語拼音\n詞根＋吳小字（原漢字）\nZ 參照物\n"
            "原型：單字詞根一般不加；詞根＋shian（相）；詞根＋nen（然）\n"
            "比較級：詞根＋ngae（限）；詞根＋soq（些）\n"
            "頂級：詞根＋veq ku（弗過）；Tsoq sy yin（足勢盈、足輪盤、作勢盈、作輪盤）後置；頂兮（敢）＋詞根 前置\n"
            "範例 黑\n原型：黑\n比較級：黑＋ngae／soq\n頂級：黑＋veq ku／Tsoq sy yin；頂兮＋黑"
        ),
    }

    corr["04/001"] = {
        "layout": "table",
        "text": (
            "吳小字\n"
            "吳小字區別於一般正字，是一種通過上下組合來表音的音素文字。"
            "一個表音吳小字的構成部件可分爲聲母符號、韻母符號（介母符號）、"
            "聲調符號（入文時一般只標變調不標聲調）。\n"
            "基本聲母符號16個，均爲清音，在其右上角添加半濁音符「。」"
            "可派生出相應的送氣聲母，添加全濁音「、」可派生出相應的濁音聲母，"
            "總計33（+5）個聲母符號。其中l、m、n、ny、ng這5個聲母默認爲陽調，"
            "有陰調變體，需要區分時添加半濁音符「。」表示相應的陰調聲母。"
        ),
        "table": {
            "caption": "聲母表",
            "headers": ["例字", "音", "例字", "音", "例字", "音"],
            "rows": [
                ["兵", "ph p b", "弗", "f v", "矛", "mh m"],
                ["刀", "th t d", "", "", "力", "lh l"],
                ["斤", "ch(i) c(i) j(i)", "興", "sh(i) zh(i)", "拿", "nh n"],
                ["了", "tsh ts dz", "式", "s z", "女", "nyh ny"],
                ["工", "kh k g", "奧", "h … gh", "午", "nk ng"],
                ["零聲母", "…", "云", "i y", "危", "u w"],
            ],
        },
    }

    corr["04/005"]["table"]["rows"][2][3] = (
        "相當於英語“beds”中的“ds”。在吳語中是“瓷、鋤、崇”等字的聲母。"
        "不是所有吳語亞方言中都存在（蘇滬嘉等地區沒有）。"
    )
    corr["04/008"]["table"]["rows"][4][2] = (
        "和普通話的“u”相似。在多數方言中是“夫、布、菩”等字的韻母。"
    )
    corr["04/010"]["table"]["rows"][4][2] = "在多數方言中是“壓、囊、白、隔”等字的韻母。"
    corr["04/010"]["table"]["rows"][7][2] = "在多數方言中是“撇、跌、接、立”等字的韻母。"
    corr["04/002"]["table"]["rows"][0] = ["a", "派", "o", "瓦", "e", "卑"]
    corr["04/011"]["table"]["rows"][0][2] = (
        "在一些方言中是“剝、握、覺、嶽”等字的韻母。在多數吳語中這個韻母和oq發生了合併。"
    )

    corr["08/001"] = {"layout": "plain", "text": ""}
    corr["09/001"] = {"layout": "plain", "text": ""}
    corr["10/001"] = {"layout": "plain", "text": "Evoke the fire within"}
    corr["10/002"] = {"layout": "plain", "text": ""}
    corr["11/001"] = {"layout": "plain", "text": ""}
    corr["11/002"] = {
        "layout": "prose",
        "text": (
            "婦人共ハ一番奥ノ部屋ニ移レ\n"
            "大切ナ物ハ皆持ツテ行ク\n"
            "コノ紙ヲ門ニ貼ツテ置ク\n"
            "便所ハ何處ニアルカ\n"
            "水桶、庖丁、笊ヲ貸シテ呉レ\n"
            "娘兒們都挪到儘後頭去\n"
            "丫頭把東西都拿去\n"
            "把要緊的東西都拿去\n"
            "把張紙貼在門外\n"
            "廁所在那裏\n"
            "茅廁在那裏\n"
            "抹布借給我\n"
            "桶刀子供我\n"
            "籮筐"
        ),
    }
    corr["11/009"] = {"layout": "plain", "text": ""}
    corr["16/001"] = {"layout": "plain", "text": "1.89米\n鳩杖的青銅杖首及杖鐓紋樣"}
    corr["16/002"] = {"layout": "plain", "text": "2"}
    corr["16/003"] = {"layout": "plain", "text": ""}
    corr["16/004"] = {"layout": "plain", "text": ""}
    corr["16/005"] = {"layout": "plain", "text": ""}
    corr["16/006"] = {"layout": "plain", "text": "西施詣吳\n復國雪耻"}
    corr["18/001"] = {"layout": "plain", "text": ""}

    corr["12/001"] = {
        "layout": "table",
        "text": (
            "小字音素表\n"
            "韻尾是獨立音節標記，鼻化韻標記即兒化標記。"
            "其他未被歸納的鼻化音和促化音可以由小字＋韻尾兩個字節的形式進行表音。\n"
            "拼寫規則：聲母／介母／韻母"
        ),
        "table": {
            "caption": "小字音素表",
            "headers": ["類", "音", "例字"],
            "rows": [
                ["聲母", "ph", "兵"],
                ["聲母", "p", "包"],
                ["聲母", "b", "白"],
                ["聲母", "f", "法"],
                ["聲母", "v", "乏"],
                ["聲母", "m", "矛"],
                ["聲母", "th", "厅"],
                ["聲母", "t", "刀"],
                ["聲母", "d", "田"],
                ["聲母", "l", "力"],
                ["聲母", "n", "拿"],
                ["聲母", "kh", "克"],
                ["聲母", "k", "工"],
                ["聲母", "g", "狂"],
                ["聲母", "h", "呼"],
                ["聲母", "gh", "号"],
                ["聲母", "ng", "午"],
                ["聲母", "ch", "启"],
                ["聲母", "c", "颈"],
                ["聲母", "dj", "白"],
                ["聲母", "sh", "兴"],
                ["聲母", "j", "巨"],
                ["聲母", "tsh", "草"],
                ["聲母", "ts", "中"],
                ["聲母", "dz", "處"],
                ["聲母", "s", "丝"],
                ["聲母", "z", "寻"],
                ["聲母", "ny", "忍"],
                ["聲母", "y", "夷"],
                ["聲母", "w", "危"],
                ["聲母", "i", "…"],
                ["聲母", "u", "○"],
                ["聲母", "'ng", ""],
                ["聲母", "'ny", ""],
                ["聲母", "'l", "阴调标记"],
                ["聲母", "'n", "阴调标记"],
                ["聲母", "'m", "阴调标记"],
                ["介母", "…", ""],
                ["介母", "i", ""],
                ["介母", "u", ""],
                ["介母", "iu", ""],
                ["介母", "r", "r 为翘舌标记"],
                ["韻母", "a", "派"],
                ["韻母", "o", "蛇"],
                ["韻母", "e", "卑"],
                ["韻母", "i", "以"],
                ["韻母", "u", "无"],
                ["韻母", "y", "私"],
                ["韻母", "ae", "万"],
                ["韻母", "oe", "元"],
                ["韻母", "ei", "每"],
                ["韻母", "ie", "钱"],
                ["韻母", "ai", "亥"],
                ["韻母", "au", "考"],
                ["韻母", "ou", "歌"],
                ["韻母", "eu", "久"],
                ["韻母", "iu", "於"],
                ["韻母", "yu", "水"],
                ["韻母", "an", "良"],
                ["韻母", "on", "从"],
                ["韻母", "en", "文"],
                ["韻母", "in", "廷"],
                ["韻母", "iuin", "训"],
                ["韻母", "ah", "发"],
                ["韻母", "oh", "复"],
                ["韻母", "eh", "出"],
                ["韻母", "ih", "亦"],
                ["韻母", "iuh", "月"],
                ["韻母", "aeh", "乏"],
                ["韻母", "aoh", "落"],
                ["韻母", "oeh", "咳"],
                ["韻母", "aen", "山"],
                ["韻母", "aon", "亡"],
                ["韻母", "oen", "官"],
                ["韻母", "…", "空韵"],
                ["聲調", "平", "依韻母音"],
                ["聲調", "上", "依韻母音"],
                ["聲調", "去", "依韻母音"],
                ["聲調", "入", "依韻母音"],
                ["聲調", "阴", "依清声母"],
                ["聲調", "阳", "依浊声母"],
                ["韻尾", "-n", "鼻化"],
                ["韻尾", "-h", "促化"],
                ["韻尾", "—", "舒化长音"],
            ],
        },
    }
    corr["12/002"] = {
        "layout": "chart",
        "text": (
            "拼寫規則\n"
            "聲母為 y\n介音無\n韻母為 —\n"
            "聲調不標為平聲（聲調僅作注音用）\n"
            "清濁看聲母，入聲看韻母\n"
            "此處為下一個字節的位置，此時沒有附加的鼻化韻和入聲韻\n"
            "書寫規則\n"
            "一般入文混寫時由於連讀變調的關係，可以不標聲調。作為注音符號時則可以標出具體的單字調。\n"
            "音譯整句外文（比如英文）可以採用隔寫法，一般和漢文混寫則不須採用隔寫法。"
            "混寫時，一般實詞盡量用普通漢字表意，詞綴及虛詞盡量用小字記音。\n"
            "「ʌ」和「ɔ」是獨立字節但非獨立音節標記。"
            "主要用在紹興以及其他南吳地區中出現 aeq、ieq、aen、oen 等一般地區不常見的入聲韻和鼻化韻時，"
            "另外在音譯外來語時可能也將用到這兩種標記。"
            "此外「ㄦ」在行文中為兒化標記，和前字形成鼻化合音。"
        ),
    }
    corr["12/003"] = {
        "layout": "plain",
        "text": "歡迎學習吳語小字\nhuoe nyin ghoq ziq ngu ngei siau zy",
    }
    corr["12/004"] = {"layout": "scan", "text": POEM_12004}
    corr["12/005"] = {
        "layout": "table",
        "text": "詞彙 讀音 釋義",
        "table": {
            "caption": "詞彙 讀音 釋義",
            "headers": ["詞彙", "讀音", "釋義"],
            "rows": [
                ["流沙畫", "leu so gho", "沙漏工藝畫，每次翻轉都能產生新畫面的沙畫"],
                ["往時天", "waon zy ka", "過去、往昔"],
                ["河海", "ghu he", "大河"],
                ["打灘", "tan the", "擱淺"],
                ["記場", "ci zan", "整個記憶，記憶存儲的地方和狀態"],
                ["一碼色", "ih mo seh", "單色"],
                ["日逐", "nih tsoh", "每天"],
                ["無衣無數", "m ka m su", "迷迷糊糊，意識不清晰"],
                ["看并看之", "khe tse khe tah", "反覆看"],
                ["夢空顛倒", "mon khon tih tau", "虛幻反覆"],
                ["交身光", "kau sen khu", "迎面擦身而過"],
                ["坎", "khe", "掉落"],
            ],
        },
    }

    dump(CORR, corr)

    spider = {key: {"layout": "scan", "text": text} for key, text in SPIDER_PAGES.items()}
    dump(SPIDER, spider)

    slides = json.loads(SLIDES.read_text(encoding="utf-8"))
    slides["03/001"] = {"layout": "plain", "text": LOGO}
    slides["06/001"] = {"layout": "plain", "text": LOGO}
    if "03/004" in slides:
        slides["03/004"]["text"] = slides["03/004"]["text"].replace(
            "十大人耐自家心浪也蠻明白勒浪",
            "十大人自家心浪也蠻明白勒浪",
        )
    dump(SLIDES, slides)

    e14 = json.loads(E14.read_text(encoding="utf-8"))
    e14["14/001"] = {
        "layout": "scan",
        "text": (
            "增補實用上海語\n"
            "不許複製\n"
            "版權所有\n"
            "著者　王廷珏\n"
            "發行兼印刷者　小林榮居\n"
            "上海吳淞路大興里五〇號\n"
            "發行所　上海美術工藝製版社出版部\n"
            "電話四一一七二\n"
            "印刷所　上海海甯路三一〇三號　蘆澤印刷所\n"
            "電話四一三〇三"
        ),
    }
    e14["14/016"] = {
        "layout": "scan",
        "text": (
            "散語第一課\n"
            "(5)一百。一百零五。二百。十。三百。廿。四百。三。五百。三十五。六百四。\n"
            "(6)一千。一千零零一。二千零十。三千一百十一。四千二百廿。五千三百廿五。\n"
            "(7)一萬零一百零一。十萬零一百廿。一百萬。一千萬。一萬萬。\n"
            "(8)一個。兩個。三個。四個。五個。六個。七個。八個。九個。十個。兩三個。三四個。七八個。\n"
            "散語第一課　二"
        ),
    }
    dump(E14, e14)
    print("wrote proofread figure drafts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
