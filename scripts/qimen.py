#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
奇门遁甲排盘脚本 - 时家拆补转盘法
以道御术，心存敬畏，占卜为参考不可执迷
"""

import sys
import datetime
from typing import Dict, List, Tuple, Optional

# ============== 常量定义 ==============

# 天干
TIANGAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']

# 地支
DIZHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']

# 六十甲子（天干地支组合）
LIUSHIGJIAZI = [tiangan + dizhi for tiangan in TIANGAN for dizhi in DIZHI]

# 八卦
BAGUA = ['坎', '坤', '震', '巽', '中', '乾', '兑', '艮', '离']

# 九星（原始宫位对应）
JIUXING = ['天蓬', '天芮', '天冲', '天辅', '天禽', '天心', '天柱', '天任', '天英']

# 八门（原始宫位对应）
BAMEN = ['休门', '死门', '伤门', '杜门', '生门', '开门', '惊门', '生门', '景门']
# 修正：八门原始位置 1休2死3伤4杜5生6开7惊8生9景
BAMEN_ORIGIN = ['休', '死', '伤', '杜', '生', '开', '惊', '生', '景']
# 重新定义八门原始宫位
BAMEN_BY_GONG = {
    1: '休', 2: '死', 3: '伤', 4: '杜', 5: '生', 6: '开', 7: '惊', 8: '生', 9: '景'
}

# 八神
BASHEN = ['值符', '螣蛇', '太阴', '六合', '白虎', '玄武', '九地', '九天']

# 三奇六仪顺序
SANQI_LIUYI = ['戊', '己', '庚', '辛', '壬', '癸', '丁', '丙', '乙']

# 洛书顺序（顺时针外宫环）
LUOSHU_RING = [1, 8, 3, 4, 9, 2, 7, 6]  # 1坎→8艮→3震→4巽→9离→2坤→7兑→6乾

# 阳遁局数表（节气:局数）
YANG_DUN_JUSHU = {
    '冬至': 1, '小寒': 2, '大寒': 3,
    '立春': 8, '雨水': 9, '惊蛰': 1,
    '春分': 3, '清明': 4, '谷雨': 5,
    '立夏': 4, '小满': 5, '芒种': 6,
    '夏至': 9, '小暑': 8, '大暑': 7,
    '立秋': 2, '处暑': 1, '白露': 9,
    '秋分': 3, '寒露': 6, '霜降': 5,
    '立冬': 6, '小雪': 5, '大雪': 4
}

# 阴遁局数表
YIN_DUN_JUSHU = {
    '夏至': 9, '小暑': 8, '大暑': 7,
    '立秋': 2, '处暑': 1, '白露': 9,
    '秋分': 3, '寒露': 6, '霜降': 5,
    '立冬': 6, '小雪': 5, '大雪': 4,
    '冬至': 1, '小寒': 2, '大寒': 3,
    '立春': 8, '雨水': 9, '惊蛰': 1,
    '春分': 3, '清明': 4, '谷雨': 5,
    '立夏': 4, '小满': 5, '芒种': 6
}

# 节气日期范围（简化：月-日）
JIEQI_RANGES = {
    '小寒': (1, 5, 1, 19), '大寒': (1, 20, 2, 3),
    '立春': (2, 4, 2, 18), '雨水': (2, 19, 3, 4),
    '惊蛰': (3, 5, 3, 19), '春分': (3, 20, 4, 4),
    '清明': (4, 5, 4, 19), '谷雨': (4, 20, 5, 4),
    '立夏': (5, 5, 5, 19), '小满': (5, 20, 6, 4),
    '芒种': (6, 5, 6, 20), '夏至': (6, 21, 7, 5),
    '小暑': (7, 6, 7, 21), '大暑': (7, 22, 8, 6),
    '立秋': (8, 7, 8, 21), '处暑': (8, 22, 9, 6),
    '白露': (9, 7, 9, 21), '秋分': (9, 22, 10, 7),
    '寒露': (10, 8, 10, 22), '霜降': (10, 23, 11, 6),
    '立冬': (11, 7, 11, 21), '小雪': (11, 22, 12, 6),
    '大雪': (12, 7, 12, 20), '冬至': (12, 21, 1, 4)
}

# 旬首对应六仪
XUNSHOU_LIUYI = {
    '甲子': '戊', '甲戌': '己', '甲申': '庚', '甲午': '辛', '甲辰': '壬', '甲寅': '癸'
}

# 空亡（旬空地支）
KONGWANG = {
    '甲子旬': ['戌', '亥'], '甲戌旬': ['申', '酉'], '甲申旬': ['午', '未'],
    '甲午旬': ['辰', '巳'], '甲辰旬': ['寅', '卯'], '甲寅旬': ['子', '丑']
}

# 驿马（根据日支）
YIMA = {
    '寅': '申', '午': '申', '戌': '申',
    '申': '寅', '子': '寅', '辰': '寅',
    '巳': '亥', '酉': '亥', '丑': '亥',
    '亥': '巳', '卯': '巳', '未': '巳'
}

# ============== 十干克应（81格局）==============
SHIGAN_KEYING = {
    '戊': {
        '戊': ('青龙伏吟', '凡事闭塞，静守为吉'),
        '乙': ('青鸟合会', '吉事更吉，凶事更凶'),
        '丙': ('青龙返首', '凡事大吉大利，逢墓迫击刑，吉事成凶'),
        '丁': ('青龙耀明', '利渴贵求名，值墓迫，招惹是非'),
        '己': ('贵人人狱', '公私皆不利'),
        '庚': ('值符飞宫', '吉事不吉，凶事更凶'),
        '辛': ('青龙折足', '吉门生助尚可谋为，逢凶门招灾失财'),
        '壬': ('青龙入天牢', '阴阳皆不利'),
        '癸': ('青龙华盖', '吉门招福，凶门多破败')
    },
    '乙': {
        '戊': ('阴害阳门', '利阴害阳'),
        '乙': ('日奇伏吟', '只宜安分守己'),
        '丙': ('奇仪顺遂', '吉星迁官进职，遇凶星夫妻离别'),
        '丁': ('奇仪相佐', '文书事吉，百事可为'),
        '己': ('日奇入墓', '被土暗昧'),
        '庚': ('日奇被刑', '争讼财产'),
        '辛': ('青龙逃走', '奴仆拐带，六畜皆伤，破财'),
        '壬': ('日奇入地', '尊卑悖乱，官灾是非'),
        '癸': ('日奇入地网', '宜遁迹修道，隐匿藏形')
    },
    '丙': {
        '戊': ('飞鸟跌穴', '谋为洞彻，可做大事'),
        '乙': ('日月并行', '公谋私为皆吉'),
        '丙': ('月奇悖师', '文书逼迫，破耗遗失'),
        '丁': ('星奇朱雀', '文书吉利，常人宜静'),
        '己': ('火悖入刑', '文书不行'),
        '庚': ('荧入太白', '门户破财，盗耗遗失'),
        '辛': ('月奇相合', '谋事成就'),
        '壬': ('火入天网', '为客不利'),
        '癸': ('月奇地网', '阴人害事')
    },
    '丁': {
        '戊': ('青龙转光', '官人升迁，常人威昌'),
        '乙': ('玉女生奇', '人遁吉格，贵人加官进禄'),
        '丙': ('星随月转', '贵人高升，常人乐极生悲'),
        '丁': ('星奇伏吟', '文书即至，喜事遂心'),
        '己': ('火入勾陈', '奸私仇冤'),
        '庚': ('星奇受阻', '文书阻隔，行人必归'),
        '辛': ('朱雀入狱', '罪人释囚，官人失位'),
        '壬': ('奇仪相合', '贵人恩诏'),
        '癸': ('朱雀投江', '文书口舌，音信沉溺')
    },
    '己': {
        '戊': ('犬遇青龙', '门吉谋望遂喜'),
        '乙': ('地户逢星', '墓神不明，遁迹隐形为宜'),
        '丙': ('火悖地户', '男人以冤相害'),
        '丁': ('朱雀入墓', '文状词讼先曲后直'),
        '己': ('地户逢鬼', '病者必死，百事不遂'),
        '庚': ('刑格返名', '词讼先动不利后动利'),
        '辛': ('游魂入墓', '易遭鬼魅小人'),
        '壬': ('地网高张', '狡童佚女'),
        '癸': ('地刑玄武', '男女疾病重危')
    },
    '庚': {
        '戊': ('天乙伏宫', '谋为百事皆凶'),
        '乙': ('太白逢星', '退吉进凶'),
        '丙': ('太白入荧', '占贼必来，为客进利为主破财'),
        '丁': ('亭亭之格', '因私匿起官司'),
        '己': ('刑格', '官司被重刑'),
        '庚': ('太白同宫', '官灾横祸'),
        '辛': ('白虎干格', '远行车折马死'),
        '壬': ('小格', '远走迷失道路'),
        '癸': ('大格', '行人不至，官司破财')
    },
    '辛': {
        '戊': ('困龙被伤', '官司破财'),
        '乙': ('白虎猖狂', '人亡家破'),
        '丙': ('干合悖师', '荧惑出现'),
        '丁': ('狱神得奇', '经商获倍利'),
        '己': ('入狱自刑', '奴仆背主'),
        '庚': ('白虎出力', '刀刃相接'),
        '辛': ('伏吟天庭', '公废私就'),
        '壬': ('凶蛇入狱', '两男争女'),
        '癸': ('误入天网', '日月失明')
    },
    '壬': {
        '戊': ('小蛇化龙', '男人发达'),
        '乙': ('小蛇得势', '女子温柔'),
        '丙': ('水蛇入火', '官灾刑禁'),
        '丁': ('干合蛇刑', '文书牵连'),
        '己': ('反吟蛇刑', '讼狱理屈'),
        '庚': ('太白擒蛇', '刑狱公案'),
        '辛': ('螣蛇相缠', '谋为不遂'),
        '壬': ('伏吟水网', '讼狱自找'),
        '癸': ('幼女奸淫', '家有丑声')
    },
    '癸': {
        '戊': ('天乙会合', '吉门财喜婚姻'),
        '乙': ('华盖逢星', '贵人禄位'),
        '丙': ('华盖悖师', '贵贱逢之皆不利'),
        '丁': ('螣蛇夭矫', '百事不利，虚惊不宁'),
        '己': ('华盖地户', '男女占之音信皆阻'),
        '庚': ('天乙大格', '行人不至，官司破财'),
        '辛': ('网盖天牢', '占病占讼皆死'),
        '壬': ('复见螣蛇', '嫁娶重婚'),
        '癸': ('天网四张', '行人失伴')
    }
}

# ============== 辅助函数 ==============

def get_gong_num(bagua: str) -> int:
    """八卦转换为宫数"""
    mapping = {'坎': 1, '坤': 2, '震': 3, '巽': 4, '中': 5, '乾': 6, '兑': 7, '艮': 8, '离': 9}
    return mapping.get(bagua, 5)

def get_bagua(gong_num: int) -> str:
    """宫数转换为八卦"""
    mapping = {1: '坎', 2: '坤', 3: '震', 4: '巽', 5: '中', 6: '乾', 7: '兑', 8: '艮', 9: '离'}
    return mapping.get(gong_num, '中')

def lujia_to_gong(tiangan: str) -> int:
    """六甲遁宫（甲子=1宫离宫位置，甲=6仪承之）
    实际上戊落在的宫就是甲子遁的宫
    戊=1宫（坎）代表甲子戊遁
    """
    # 按洛书：1坎、2坤、3震、4巽、5中、6乾、7兑、8艮、9离
    # 三奇六仪顺序：戊己庚辛壬癸丁丙乙
    # 戊在1宫，己在9宫，庚在2宫，辛在3宫，壬在4宫，癸在5宫，丁在6宫，丙在7宫，乙在8宫
    luoshu_tiangan = {
        '戊': 1, '己': 9, '庚': 2, '辛': 3, '壬': 4, '癸': 5, '丁': 6, '丙': 7, '乙': 8
    }
    return luoshu_tiangan.get(tiangan, 5)

# ============== 四柱计算 ==============

def calc_year_ganzhi(year: int) -> str:
    """计算年干支"""
    offset = (year - 4) % 60
    return LIUSHIGJIAZI[offset]

def calc_month_ganzhi(year_gan: str, month: int) -> str:
    """计算月干支
    口诀：年上起月法
    甲己之年丙作首，乙庚之年戊为头，
    丙辛必定寻庚起，丁壬壬位顺行流，
    戊癸之年何方发，甲寅之上好追求
    """
    month_gan_start = {
        '甲': '丙', '己': '丙',
        '乙': '戊', '庚': '戊',
        '丙': '庚', '辛': '庚',
        '丁': '壬', '壬': '壬',
        '戊': '甲', '癸': '甲'
    }
    start_gan = month_gan_start.get(year_gan, '甲')
    start_idx = TIANGAN.index(start_gan)
    gan_idx = (start_idx + month - 1) % 10
    zhi_idx = (month + 1) % 12  # 月支从寅开始
    return TIANGAN[gan_idx] + DIZHI[zhi_idx]

def calc_day_ganzhi(date: datetime.date) -> str:
    """计算日干支
    以1900年1月31日(己未日)为基准计算
    实际基准：1900年1月1日是戊子日
    """
    # 基准日期：1900年1月1日（戊子日）
    base_date = datetime.date(1900, 1, 1)
    base_ganzhi_idx = TIANGAN.index('戊') * 12 + DIZHI.index('子')
    
    days_diff = (date - base_date).days
    ganzhi_idx = (base_ganzhi_idx + days_diff) % 60
    
    return LIUSHIGJIAZI[ganzhi_idx]

def calc_hour_ganzhi(day_gan: str, hour: int) -> str:
    """计算时干支
    口诀：甲己还生甲
    子时=0（23-1点），丑时=1（1-3点），...
    """
    day_gan_idx = TIANGAN.index(day_gan)
    # 甲己日起甲子时
    if day_gan in ['甲', '己']:
        start_gan_idx = 0  # 甲子
    elif day_gan in ['乙', '庚']:
        start_gan_idx = 2  # 丙子
    elif day_gan in ['丙', '辛']:
        start_gan_idx = 4  # 戊子
    elif day_gan in ['丁', '壬']:
        start_gan_idx = 6  # 庚子
    else:  # 戊、癸
        start_gan_idx = 8  # 壬子
    
    start_zhi_idx = 0  # 总是子时开始
    gan_idx = (start_gan_idx + hour) % 10
    zhi_idx = (start_zhi_idx + hour) % 12
    
    return TIANGAN[gan_idx] + DIZHI[zhi_idx]

def get_hour_index(hour: int) -> int:
    """将小时转换为时辰序号（0-11）"""
    if 23 <= hour or hour < 1:
        return 0  # 子时
    elif 1 <= hour < 3:
        return 1  # 丑时
    elif 3 <= hour < 5:
        return 2  # 寅时
    elif 5 <= hour < 7:
        return 3  # 卯时
    elif 7 <= hour < 9:
        return 4  # 辰时
    elif 9 <= hour < 11:
        return 5  # 巳时
    elif 11 <= hour < 13:
        return 6  # 午时
    elif 13 <= hour < 15:
        return 7  # 未时
    elif 15 <= hour < 17:
        return 8  # 申时
    elif 17 <= hour < 19:
        return 9  # 酉时
    elif 19 <= hour < 21:
        return 10  # 戌时
    else:
        return 11  # 亥时

def get_xunsho(ganzhi: str) -> str:
    """获取旬首（找到该日属于哪一旬）"""
    ganzhi_idx = LIUSHIGJIAZI.index(ganzhi)
    xun_start = (ganzhi_idx // 10) * 10
    return LIUSHIGJIAZI[xun_start][:1] + LIUSHIGJIAZI[xun_start][1]

# ============== 节气和定局 ==============

def get_jieqi(month: int, day: int) -> str:
    """根据日期判断节气"""
    for jieqi, (sm, sd, em, ed) in JIEQI_RANGES.items():
        if sm == em:
            if sm == month and sd <= day <= ed:
                return jieqi
        else:
            if (month == sm and day >= sd) or (month == em and day <= ed):
                return jieqi
    return '冬至'  # 默认

def is_yang_dun(jieqi: str) -> bool:
    """判断是否阳遁"""
    return jieqi not in ['夏至', '小暑', '大暑', '立秋', '处暑', '白露', '秋分', '寒露', '霜降', '立冬', '小雪', '大雪']

def calc_juju(jieqi: str, day_ganzhi: str) -> Tuple[int, bool]:
    """计算局数（拆补法）
    返回：(局数, 是否阳遁)
    """
    yang_dun = is_yang_dun(jieqi)
    
    # 获取该节气的标准局数
    if yang_dun:
        ju_num = YANG_DUN_JUSHU.get(jieqi, 1)
    else:
        ju_num = YIN_DUN_JUSHU.get(jieqi, 9)
    
    # 拆补法：根据符头确定三元
    day_gan = day_ganzhi[0]
    ganzhi_idx = LIUSHIGJIAZI.index(day_ganzhi)
    
    # 符头是日干为甲或己的日子
    # 符头序号：甲子旬=0, 甲戌旬=1, 甲申旬=2, ...
    fuchou_idx = (ganzhi_idx // 5) % 3  # 0=上元, 1=中元, 2=下元
    
    # 符头位置
    fuchou_pos = (ganzhi_idx // 5) * 5
    fuchou_ganzhi = LIUSHIGJIAZI[fuchou_pos]
    
    # 拆补法调整局数
    # 上元用一七四/九三六的前一个，中元用中一个，下元用后一个
    if yang_dun:
        base_jus = {1: [1, 7, 4], 2: [2, 8, 5], 3: [3, 9, 6],
                    8: [8, 5, 2], 9: [9, 6, 3], 4: [4, 1, 7],
                    5: [5, 2, 8], 6: [6, 3, 9], 7: [7, 4, 1]}
    else:
        base_jus = {9: [9, 3, 6], 8: [8, 2, 5], 7: [7, 1, 4],
                    2: [2, 5, 8], 1: [1, 4, 7], 9: [9, 6, 3],
                    3: [3, 6, 9], 6: [6, 9, 3], 4: [4, 7, 1]}
    
    jus = base_jus.get(ju_num, [ju_num, ju_num, ju_num])
    adjusted_ju = jus[fuchou_idx]
    
    return adjusted_ju, yang_dun

# ============== 地盘排布 ==============

def get_diPan(ju_num: int, yang_dun: bool) -> Dict[int, str]:
    """计算地盘排布（转盘法）
    返回：{宫数: 天干}
    """
    dipan = {}
    
    # 戊的起始位置：局数宫
    start_gong = ju_num
    if start_gong > 5:
        start_gong = ju_num - 8  # 阳遁超过9的处理（实际不会超过）
    
    # 三奇六仪顺序
    for i, yi in enumerate(SANQI_LIUYI):
        if yang_dun:
            gong = ((start_gong - 1 + i) % 9) + 1
        else:
            gong = ((start_gong - 1 - i) % 9) + 1
        dipan[gong] = yi
    
    # 中五宫寄坤二宫
    dipan[5] = dipan.get(5, '癸')  # 癸落在中宫
    
    return dipan

# ============== 值符值使 ==============

def get_xunsho_liuYi(xunsho: str) -> str:
    """获取旬首对应的六仪"""
    xun_gan = xunsho[0]
    xun_map = {'甲': '戊', '己': '己', '庚': '庚', '辛': '辛', '壬': '壬', '癸': '癸'}
    return xun_map.get(xun_gan, '戊')

def get_zhibiao(xunsho: str, dipan: Dict[int, str], hour_ganzhi: str) -> Tuple[str, int, str, int]:
    """确定值符和值使
    返回：(值符星, 值符宫, 值使门, 值使宫)
    """
    xunsho_gan = xunsho[0]
    # 旬首六仪
    liuyi = XUNSHOU_LIUYI.get(xunsho[:2], '戊')
    
    # 找到旬首六仪在地盘上的位置
    zhi_gong = None
    for gong, gan in dipan.items():
        if gan == liuyi:
            zhi_gong = gong
            break
    
    if zhi_gong is None:
        zhi_gong = lujia_to_gong(liuyi)
    
    # 值符星：地盘宫位对应的九星
    star_idx = zhi_gong - 1 if zhi_gong <= 9 else 4
    if star_idx < 0:
        star_idx = 0
    zhi_star = JIUXING[star_idx]
    
    # 值使门：地盘宫位对应的八门
    men_idx = zhi_gong - 1 if zhi_gong <= 9 else 1
    if men_idx < 0:
        men_idx = 0
    zhi_men = BAMEN_ORIGIN[men_idx] + '门'
    
    return zhi_star, zhi_gong, zhi_men, zhi_gong

# ============== 天盘排布 ==============

def get_tianPan(xunsho: str, dipan: Dict[int, str], hour_ganzhi: str, yang_dun: bool) -> Dict[int, str]:
    """计算天盘排布
    返回：{宫数: 天干}
    """
    tianpan = {}
    
    # 找到时干在地盘的位置
    hour_gan = hour_ganzhi[0]
    
    # 旬首六仪
    xunsho_gan = xunsho[0]
    liuyi = XUNSHOU_LIUYI.get(xunsho[:2], '戊')
    
    # 找到值符宫（旬首六仪在地盘的位置）
    zhi_gong = lujia_to_gong(liuyi)
    
    # 找到时干在地盘的宫
    hour_gong = None
    for gong, gan in dipan.items():
        if gan == hour_gan:
            hour_gong = gong
            break
    if hour_gong is None:
        hour_gong = lujia_to_gong(hour_gan)
    
    # 计算转动步数
    # 洛书环：1→8→3→4→9→2→7→6
    if zhi_gong in LUOSHU_RING and hour_gong in LUOSHU_RING:
        zhi_ring_idx = LUOSHU_RING.index(zhi_gong)
        hour_ring_idx = LUOSHU_RING.index(hour_gong)
        steps = (hour_ring_idx - zhi_ring_idx) % 8
    else:
        # 中宫处理
        steps = 0
    
    # 转动地盘干
    for gong, gan in dipan.items():
        if gong == 5:
            continue  # 中宫特殊处理
        if gong in LUOSHU_RING:
            ring_idx = LUOSHU_RING.index(gong)
            new_ring_idx = (ring_idx + steps) % 8
            new_gong = LUOSHU_RING[new_ring_idx]
            tianpan[new_gong] = gan
        else:
            tianpan[gong] = gan
    
    # 中宫：寄坤二宫
    tianpan[5] = tianpan.get(2, '癸')
    
    return tianpan

# ============== 九星排布 ==============

def get_jiuXing(zhi_gong: int, hour_ganzhi: str, dipan: Dict[int, str], yang_dun: bool) -> Dict[int, str]:
    """计算九星排布
    返回：{宫数: 九星}
    """
    jiuxing = {}
    
    # 找到时干在地盘的宫
    hour_gan = hour_ganzhi[0]
    hour_gong = lujia_to_gong(hour_gan)
    
    # 旬首六仪的位置
    liuyi = XUNSHOU_LIUYI.get(hour_ganzhi[:2], '戊')
    zhi_gong = lujia_to_gong(liuyi)
    
    # 计算转动步数（与天盘相同）
    if zhi_gong in LUOSHU_RING and hour_gong in LUOSHU_RING:
        zhi_ring_idx = LUOSHU_RING.index(zhi_gong)
        hour_ring_idx = LUOSHU_RING.index(hour_gong)
        steps = (hour_ring_idx - zhi_ring_idx) % 8
    else:
        steps = 0
    
    # 九星原始位置
    origin_stars = {1: '天蓬', 2: '天芮', 3: '天冲', 4: '天辅', 5: '天禽', 6: '天心', 7: '天柱', 8: '天任', 9: '天英'}
    
    # 按宫数排列九星
    for gong in range(1, 10):
        if gong == 5:
            continue  # 中宫天禽特殊处理
        if gong in LUOSHU_RING:
            ring_idx = LUOSHU_RING.index(gong)
            new_ring_idx = (ring_idx + steps) % 8
            new_gong = LUOSHU_RING[new_ring_idx]
            jiuxing[gong] = origin_stars[new_gong]
        else:
            jiuxing[gong] = origin_stars[gong]
    
    # 中宫：天禽随天芮
    jiuxing[5] = '天禽'
    
    return jiuxing

# ============== 八门排布 ==============

def get_baMen(zhi_gong: int, hour_ganzhi: str, day_ganzhi: str, yang_dun: bool) -> Dict[int, str]:
    """计算八门排布
    返回：{宫数: 八门}
    """
    bamen = {}
    
    # 时干落宫
    hour_gan = hour_ganzhi[0]
    hour_gong = lujia_to_gong(hour_gan)
    
    # 旬首
    day_gan = day_ganzhi[0]
    xunsho_gan = (TIANGAN.index(day_gan) // 6) * 6  # 找到甲
    # 简化的旬首确定
    day_idx = LIUSHIGJIAZI.index(day_ganzhi)
    xun_idx = day_idx % 10
    if xun_idx >= 6:
        xun_idx -= 6
    xun_start = day_idx - xun_idx
    xunsho = LIUSHIGJIAZI[xun_start]
    
    # 旬首六仪
    liuyi = XUNSHOU_LIUYI.get(xunsho[:2], '戊')
    
    # 值符宫
    zhi_gong = lujia_to_gong(liuyi)
    
    # 计算时干到旬首的间隔
    hour_idx = TIANGAN.index(hour_gan)
    liuyi_idx = SANQI_LIUYI.index(liuyi)
    hourDiff = (hour_idx - liuyi_idx + 10) % 10
    if hourDiff > 5:
        hourDiff = hourDiff - 10
    hourDiff = abs(hourDiff)
    
    # 值使门位置
    origin_men = {1: '休', 2: '死', 3: '伤', 4: '杜', 5: '生', 6: '开', 7: '惊', 8: '生', 9: '景'}
    
    # 计算值使门应该落在的宫
    if yang_dun:
        zhi_gong_start = zhi_gong
        # 从值符宫出发，按数字顺序走hourDiff步
        men_gong = ((zhi_gong_start - 1 + hourDiff) % 9) + 1
    else:
        zhi_gong_start = zhi_gong
        men_gong = ((zhi_gong_start - 1 - hourDiff) % 9) + 1
    
    # 处理中宫寄坤
    if men_gong == 5:
        men_gong = 2
    
    # 得到值使门的落宫后，将所有八门平移
    # 计算平移量
    target_gong = 0
    for g, m in origin_men.items():
        if m == origin_men.get(men_gong, '生') and g != 5:
            target_gong = g
            break
    
    shift = men_gong - target_gong if target_gong > 0 else 0
    
    # 排列八门
    for gong in range(1, 10):
        if gong == 5:
            bamen[gong] = '生'  # 中宫寄坤，生门
            continue
        new_gong = ((gong - 1 + shift) % 9) + 1
        if new_gong == 5:
            new_gong = 2
        bamen[new_gong] = origin_men.get(gong, '休')
    
    return bamen

# ============== 八神排布 ==============

def get_baShen(zhi_gong: int, yang_dun: bool) -> Dict[int, str]:
    """计算八神排布
    返回：{宫数: 八神}
    """
    bashen = {}
    
    # 值符位置
    bashen[zhi_gong] = '值符'
    
    # 其他七神沿洛书环排列
    ring_idx = LUOSHU_RING.index(zhi_gong) if zhi_gong in LUOSHU_RING else 0
    
    for i in range(1, 8):
        if yang_dun:
            new_ring_idx = (ring_idx + i) % 8
        else:
            new_ring_idx = (ring_idx - i) % 8
        new_gong = LUOSHU_RING[new_ring_idx]
        bashen[new_gong] = BASHEN[i]
    
    # 中宫寄坤二宫
    bashen[5] = bashen.get(2, '九天')
    
    return bashen

# ============== 格局识别 ==============

def recognize_gexin(tianpan: Dict[int, str], dipan: Dict[int, str], 
                    jiuxing: Dict[int, str], bamen: Dict[int, str],
                    bashen: Dict[int, str], yang_dun: bool) -> Dict[str, List[str]]:
    """识别格局
    返回：{'吉': [格局列表], '凶': [格局列表]}
    """
    gexin = {'吉': [], '凶': []}
    
    # 1. 天盘与地盘组合（十干克应）
    for gong in range(1, 10):
        tgan = tianpan.get(gong, '')
        dgan = dipan.get(gong, '')
        if tgan and dgan:
            # 十干克应
            if tgan in SHIGAN_KEYING and dgan in SHIGAN_KEYING[tgan]:
                name, desc = SHIGAN_KEYING[tgan][dgan]
                # 判断吉凶
                is_ji = any(kw in name for kw in ['遁', '诈', '得使', '吉', '利', '成', '合', '守'])
                is_xiong = any(kw in name for kw in ['凶', '破', '逃', '狂', '投江', '夭矫', '入墓', '伏吟', '反吟', '格', '刑', '击', '墓'])
                if is_ji and not is_xiong:
                    gexin['吉'].append(f"{tgan}+{dgan}：{name}")
                elif is_xiong:
                    gexin['凶'].append(f"{tgan}+{dgan}：{name}")
    
    # 2. 九遁
    for gong in range(1, 10):
        tgan = tianpan.get(gong, '')
        men = bamen.get(gong, '')
        shen = bashen.get(gong, '')
        
        if tgan == '丙' and men == '生' and gong == 9:
            gexin['吉'].append('天遁：丙+生门+九宫，百事生旺，利求官行商')
        if tgan == '乙' and men == '开' and shen == '九天':
            gexin['吉'].append('龙遁：乙+开门+九天，利水战河渡')
        if tgan == '丁' and men == '休' and shen == '太阴':
            gexin['吉'].append('人遁：丁+休门+太阴，和谈求贤，结婚交易')
        if tgan == '乙' and men == '开' and shen == '九地':
            gexin['吉'].append('地遁：乙+开门+九地，百事皆吉，宜修造安坟')
        if tgan == '丙' and men == '开' and shen == '九天':
            gexin['吉'].append('云遁：丙+开门+九天，利云游求谒')
        if tgan == '辛' and men == '开' and shen == '九天':
            gexin['吉'].append('风遁：辛+开门+巽，利出行')
        if tgan == '丙' and men == '惊' and shen == '六合':
            gexin['吉'].append('神遁：丙+惊门+六合，利争战')
        if tgan == '壬' and men == '死' and shen == '九地':
            gexin['吉'].append('鬼遁：壬+死门+九地，利偷营劫寨')
    
    # 3. 三奇得使
    for gong in range(1, 10):
        tgan = tianpan.get(gong, '')
        men = bamen.get(gong, '')
        if tgan in ['乙', '丙', '丁'] and men in ['休', '生', '伤', '杜', '景', '死', '惊', '开']:
            if men in ['生', '开', '休']:
                gexin['吉'].append(f'三奇得使：{tgan}+{men}，诸事大吉')
    
    # 4. 伏吟
    fuxin = True
    for gong in range(1, 10):
        if tianpan.get(gong, '') != dipan.get(gong, ''):
            fuxin = False
            break
    if fuxin:
        gexin['凶'].append('伏吟：天地盘相同，凡事闭塞，宜静不宜动')
    
    # 5. 反吟（对宫相冲）
    fanxin = False
    opposite = {1: 9, 2: 8, 3: 7, 4: 6, 5: 5, 6: 4, 7: 3, 8: 2, 9: 1}
    for gong in range(1, 10):
        if tianpan.get(gong, '') == dipan.get(opposite[gong], ''):
            fanxin = True
            break
    if fanxin:
        gexin['凶'].append('反吟：天地盘对冲，事多反复')
    
    # 6. 三奇入墓
    for gong in range(1, 10):
        tgan = tianpan.get(gong, '')
        if tgan == '乙' and gong == 6:
            gexin['凶'].append('乙奇入墓：乾六宫，不利')
        if tgan == '丙' and gong == 6:
            gexin['凶'].append('丙奇入墓：乾六宫，不利')
        if tgan == '丁' and gong == 8:
            gexin['凶'].append('丁奇入墓：艮八宫，不利')
    
    # 7. 六仪击刑
    for gong in range(1, 10):
        tgan = tianpan.get(gong, '')
        if tgan == '戊' and gong == 3:
            gexin['凶'].append('甲子戊击刑：震三宫')
        if tgan == '己' and gong == 2:
            gexin['凶'].append('甲戌己击刑：坤二宫')
        if tgan == '庚' and gong == 8:
            gexin['凶'].append('甲申庚击刑：艮八宫')
        if tgan == '辛' and gong == 9:
            gexin['凶'].append('甲午辛击刑：离九宫')
        if tgan == '壬' and gong == 4:
            gexin['凶'].append('甲辰壬击刑：巽四宫')
        if tgan == '癸' and gong == 4:
            gexin['凶'].append('甲寅癸击刑：巽四宫')
    
    # 8. 五不遇时
    # （需要在调用时传入日干和时干）
    
    # 去重
    gexin['吉'] = list(set(gexin['吉']))
    gexin['凶'] = list(set(gexin['凶']))
    
    return gexin

def check_wubuyushi(day_gan: str, hour_gan: str) -> Tuple[bool, str]:
    """检查五不遇时
    时干克日干为五不遇时
    """
    tiangan_order = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']
    day_idx = tiangan_order.index(day_gan)
    hour_idx = tiangan_order.index(hour_gan)
    
    # 时干克日干（隔七位为克）
    diff = (hour_idx - day_idx) % 10
    if diff == 7:
        return True, f"五不遇时：时干{hour_gan}克日干{day_gan}，百事皆凶"
    return False, ""

def get_duanYu(tianpan: Dict[int, str], dipan: Dict[int, str],
               jiuxing: Dict[int, str], bamen: Dict[int, str],
               bashen: Dict[int, str], gexin: Dict[str, List[str]],
               yang_dun: bool) -> str:
    """生成断语"""
    duanyu = []
    
    # 总评
    if len(gexin['吉']) > len(gexin['凶']):
        duanyu.append("◆ 综合评断：吉多凶少，整体格局尚可")
    elif len(gexin['凶']) > len(gexin['吉']):
        duanyu.append("◆ 综合评断：凶多吉少，整体格局需谨慎")
    else:
        duanyu.append("◆ 综合评断：吉凶参半，宜审时度势")
    
    # 重点格局
    if gexin['吉']:
        duanyu.append(f"◆ 吉利因素：{'；'.join(gexin['吉'][:3])}")
    if gexin['凶']:
        duanyu.append(f"◆ 需防事项：{'；'.join(gexin['凶'][:3])}")
    
    # 值符星分析
    zhi_gong = None
    for gong, shen in bashen.items():
        if shen == '值符':
            zhi_gong = gong
            break
    
    if zhi_gong:
        star = jiuxing.get(zhi_gong, '天蓬')
        duanyu.append(f"◆ 值符落宫：{star}，{'吉' if star in ['天辅', '天禽', '天心', '天任'] else '凶'}")
    
    # 值使门分析
    men_gong = None
    for gong, men in bamen.items():
        if men == '开门' or men == '生门' or men == '休门':
            men_gong = gong
            break
    
    if men_gong:
        men = bamen.get(zhi_gong, '休')
        duanyu.append(f"◆ 值使门：{men}，{'吉门' if men in ['开', '休', '生'] else '凶门'}")
    
    # 阴阳遁提示
    if yang_dun:
        duanyu.append("◆ 阳遁用事：宜积极进取，顺势而为")
    else:
        duanyu.append("◆ 阴遁用事：宜静待时机，保守行事")
    
    # 注意事项
    duanyu.append("")
    duanyu.append("【以上为格局分析，仅供参考】")
    duanyu.append("【以道御术，心存敬畏，不可执迷】")
    
    return "\n".join(duanyu)

# ============== 主排盘函数 ==============

def qimen_pan(date: datetime.date, hour: int) -> Dict:
    """奇门遁甲排盘主函数"""
    year = date.year
    month = date.month
    day = date.day
    
    # 1. 计算四柱
    year_ganzhi = calc_year_ganzhi(year)
    month_ganzhi = calc_month_ganzhi(year_ganzhi[0], month)
    day_ganzhi = calc_day_ganzhi(date)
    hour_index = get_hour_index(hour)
    hour_ganzhi = calc_hour_ganzhi(day_ganzhi[0], hour_index)
    
    # 2. 节气
    jieqi = get_jieqi(month, day)
    yang_dun = is_yang_dun(jieqi)
    
    # 3. 定局
    ju_num, yang_dun = calc_juju(jieqi, day_ganzhi)
    
    # 4. 旬首
    xunsho = get_xunsho(day_ganzhi)
    xunsho_gan = xunsho[:1]
    
    # 5. 地盘
    dipan = get_diPan(ju_num, yang_dun)
    
    # 6. 值符值使
    zhi_star, zhi_gong, zhi_men, zhi_men_gong = get_zhibiao(xunsho, dipan, hour_ganzhi)
    
    # 7. 天盘
    tianpan = get_tianPan(xunsho, dipan, hour_ganzhi, yang_dun)
    
    # 8. 九星
    jiuxing = get_jiuXing(zhi_gong, hour_ganzhi, dipan, yang_dun)
    
    # 9. 八门
    bamen = get_baMen(zhi_gong, hour_ganzhi, day_ganzhi, yang_dun)
    
    # 10. 八神
    bashen = get_baShen(zhi_gong, yang_dun)
    
    # 11. 空亡
    day_zhi = day_ganzhi[1]
    kongwang_list = KONGWANG.get(xunsho[:2] + '旬', ['辰', '巳'])
    
    # 12. 驿马
    yima = YIMA.get(day_zhi, '申')
    
    # 13. 格局
    gexin = recognize_gexin(tianpan, dipan, jiuxing, bamen, bashen, yang_dun)
    
    # 14. 五不遇时
    is_wby, wby_desc = check_wubuyushi(day_ganzhi[0], hour_ganzhi[0])
    if is_wby:
        gexin['凶'].append(wby_desc)
    
    # 15. 断语
    duanyu = get_duanYu(tianpan, dipan, jiuxing, bamen, bashen, gexin, yang_dun)
    
    return {
        'date': date,
        'hour': hour,
        'year_ganzhi': year_ganzhi,
        'month_ganzhi': month_ganzhi,
        'day_ganzhi': day_ganzhi,
        'hour_ganzhi': hour_ganzhi,
        'jieqi': jieqi,
        'yang_dun': yang_dun,
        'ju_num': ju_num,
        'xunsho': xunsho,
        'zhi_star': zhi_star,
        'zhi_men': zhi_men,
        'kongwang': kongwang_list,
        'yima': yima,
        'dipan': dipan,
        'tianpan': tianpan,
        'jiuxing': jiuxing,
        'bamen': bamen,
        'bashen': bashen,
        'gexin': gexin,
        'duanyu': duanyu
    }

# ============== 输出格式化 ==============

def format_output(result: Dict) -> str:
    """格式化输出排盘结果"""
    lines = []
    
    # 标题
    dun_type = "阳遁" if result['yang_dun'] else "阴遁"
    lines.append("═" * 55)
    lines.append(f"  奇门遁甲排盘 — {dun_type} {result['ju_num']}局")
    lines.append("═" * 55)
    
    # 时间信息
    hour_display = result['hour']
    if hour_display == 0:
        hour_display = 24
    lines.append(f"  时间：{result['date'].year}年{result['date'].month}月{result['date'].day}日 {hour_display-1}:00-{hour_display+1}:00")
    lines.append(f"  四柱：{result['year_ganzhi']} {result['month_ganzhi']} {result['day_ganzhi']} {result['hour_ganzhi']}")
    lines.append(f"  节气：{result['jieqi']}  旬首：{result['xunsho']}")
    lines.append(f"  值符：{result['zhi_star']}  值使：{result['zhi_men']}")
    lines.append(f"  空亡：{' '.join(result['kongwang'])}  驿马：{result['yima']}")
    lines.append("═" * 55)
    
    # 九宫排盘
    lines.append("")
    
    # 宫位标签
    labels = {1: '坎一宫', 2: '坤二宫', 3: '震三宫', 4: '巽四宫', 
               5: '中五宫', 6: '乾六宫', 7: '兑七宫', 8: '艮八宫', 9: '离九宫'}
    
    def get_gong_row(gongs):
        """获取一行三宫的数据"""
        rows = ['', '', '', '', '']
        for gong in gongs:
            shen = result['bashen'].get(gong, '　')
            star = result['jiuxing'].get(gong, '　')
            tgan = result['tianpan'].get(gong, '　')
            dgan = result['dipan'].get(gong, '　')
            men = result['bamen'].get(gong, '　')
            label = labels.get(gong, '')
            
            # 每宫宽度13字符
            rows[0] += f"│{shen:^13}"
            rows[1] += f"│{star:^13}"
            rows[2] += f"│{tgan}/{dgan:^10}"
            rows[3] += f"│{men:^13}"
            rows[4] += f"│{label:^13}"
        rows = [r + '│' for r in rows]
        return rows
    
    # 上分隔线
    lines.append("┌─────────────┬─────────────┬─────────────┐")
    
    # 第一行（巽四、离九、坤二）
    for r in get_gong_row([4, 9, 2]):
        lines.append(r)
    
    lines.append("├─────────────┼─────────────┼─────────────┤")
    
    # 第二行（震三、中五、兑七）
    for r in get_gong_row([3, 5, 7]):
        lines.append(r)
    
    lines.append("├─────────────┼─────────────┼─────────────┤")
    
    # 第三行（艮八、坎一、乾六）
    for r in get_gong_row([8, 1, 6]):
        lines.append(r)
    
    lines.append("└─────────────┴─────────────┴─────────────┘")
    
    # 格局分析
    lines.append("")
    lines.append("【格局分析】")
    if result['gexin']['吉']:
        lines.append(f"  吉格：{'；'.join(result['gexin']['吉'])}")
    if result['gexin']['凶']:
        lines.append(f"  凶格：{'；'.join(result['gexin']['凶'])}")
    if not result['gexin']['吉'] and not result['gexin']['凶']:
        lines.append("  （当前节气无明显吉凶格局）")
    
    # 断语
    lines.append("")
    lines.append("【断语】")
    for line in result['duanyu'].split('\n'):
        lines.append(f"  {line}")
    
    lines.append("═" * 55)
    
    return '\n'.join(lines)


# ============== 面朝方位分析 ==============

# 方位映射
FACE_DIRECTIONS = {
    'north': 1, '坎': 1, '坎一宫': 1, '1': 1,
    'southwest': 2, '坤': 2, '坤二宫': 2, '2': 2,
    'east': 3, '震': 3, '震三宫': 3, '3': 3,
    'southeast': 4, '巽': 4, '巽四宫': 4, '4': 4,
    'center': 5, '中': 5, '中五宫': 5, '5': 5,
    'northwest': 6, '乾': 6, '乾六宫': 6, '6': 6,
    'west': 7, '兑': 7, '兑七宫': 7, '7': 7,
    'northeast': 8, '艮': 8, '艮八宫': 8, '8': 8,
    'south': 9, '离': 9, '离九宫': 9, '9': 9
}

# 方位名称
DIRECTION_NAMES = {
    1: ('北', '坎'),
    2: ('西南', '坤'),
    3: ('东', '震'),
    4: ('东南', '巽'),
    5: ('中', '中'),
    6: ('西北', '乾'),
    7: ('西', '兑'),
    8: ('东北', '艮'),
    9: ('南', '离')
}

# 对宫关系
OPPOSITE_GONG = {1: 9, 2: 8, 3: 7, 4: 6, 5: 5, 6: 4, 7: 3, 8: 2, 9: 1}

# 宫位五行
GONG_WUXING = {
    1: '水', 2: '土', 3: '木', 4: '木', 5: '土',
    6: '金', 7: '金', 8: '土', 9: '火'
}

# 五行生克关系
WUXING_SHENG = {'木': '火', '火': '土', '土': '金', '金': '水', '水': '木'}
WUXING_KE = {'木': '土', '土': '水', '水': '火', '火': '金', '金': '木'}

def parse_face_direction(face_input: str) -> int:
    """解析面朝方位输入，返回宫数"""
    if not face_input:
        return None
    face_input = face_input.strip().lower()
    return FACE_DIRECTIONS.get(face_input)

def get_opposite_gong(gong: int) -> int:
    """获取对宫"""
    return OPPOSITE_GONG.get(gong, 5)

def analyze_face_direction(result: Dict, face_gong: int) -> str:
    """分析面朝方位的向坐关系"""
    lines = []
    
    xiang_gong = face_gong  # 向宫（面朝方向）
    zuo_gong = get_opposite_gong(face_gong)  # 坐宫（背后方向）
    
    xiang_dir, xiang_bagua = DIRECTION_NAMES.get(xiang_gong, ('?', '?'))
    zuo_dir, zuo_bagua = DIRECTION_NAMES.get(zuo_gong, ('?', '?'))
    
    lines.append("")
    lines.append("【面朝方位分析】")
    lines.append(f"  面朝：{xiang_dir}（{xiang_bagua}{xiang_gong}宫）→ 向宫")
    lines.append(f"  坐方：{zuo_dir}（{zuo_bagua}{zuo_gong}宫）→ 坐宫")
    lines.append("")
    
    # 向宫信息
    xiang_sheng = result['bashen'].get(xiang_gong, '　')
    xiang_star = result['jiuxing'].get(xiang_gong, '　')
    xiang_tgan = result['tianpan'].get(xiang_gong, '　')
    xiang_dgan = result['dipan'].get(xiang_gong, '　')
    xiang_men = result['bamen'].get(xiang_gong, '　')
    
    # 向宫格局
    xiang_gexin = ""
    if xiang_tgan in SHIGAN_KEYING and xiang_dgan in SHIGAN_KEYING[xiang_tgan]:
        xiang_name, xiang_desc = SHIGAN_KEYING[xiang_tgan][xiang_dgan]
        xiang_gexin = f"{xiang_name}，{xiang_desc}"
    
    lines.append(f"  ◆ 向宫（事态方）— {xiang_bagua}{xiang_gong}宫")
    lines.append(f"    {xiang_tgan}+{xiang_dgan} · {xiang_star} · {xiang_men} · {xiang_sheng}")
    if xiang_gexin:
        lines.append(f"    格局：{xiang_gexin}")
    else:
        lines.append(f"    格局：（无特定吉凶格局）")
    
    # 向宫吉凶判断
    xiang_ji = '吉' if xiang_men in ['开', '休', '生'] else ('凶' if xiang_men in ['死', '惊', '伤'] else '平')
    xiang_star_ji = '吉' if xiang_star in ['天辅', '天禽', '天心', '天任'] else '凶'
    lines.append(f"    {xiang_men}为{xiang_ji}门，{xiang_star}为{xiang_star_ji}星")
    lines.append("")
    
    # 坐宫信息
    zuo_sheng = result['bashen'].get(zuo_gong, '　')
    zuo_star = result['jiuxing'].get(zuo_gong, '　')
    zuo_tgan = result['tianpan'].get(zuo_gong, '　')
    zuo_dgan = result['dipan'].get(zuo_gong, '　')
    zuo_men = result['bamen'].get(zuo_gong, '　')
    
    # 坐宫格局
    zuo_gexin = ""
    if zuo_tgan in SHIGAN_KEYING and zuo_dgan in SHIGAN_KEYING[zuo_tgan]:
        zuo_name, zuo_desc = SHIGAN_KEYING[zuo_tgan][zuo_dgan]
        zuo_gexin = f"{zuo_name}，{zuo_desc}"
    
    lines.append(f"  ◆ 坐宫（己方）— {zuo_bagua}{zuo_gong}宫")
    lines.append(f"    {zuo_tgan}+{zuo_dgan} · {zuo_star} · {zuo_men} · {zuo_sheng}")
    if zuo_gexin:
        lines.append(f"    格局：{zuo_gexin}")
    else:
        lines.append(f"    格局：（无特定吉凶格局）")
    
    # 坐宫吉凶判断
    zuo_ji = '吉' if zuo_men in ['开', '休', '生'] else ('凶' if zuo_men in ['死', '惊', '伤'] else '平')
    zuo_star_ji = '吉' if zuo_star in ['天辅', '天禽', '天心', '天任'] else '凶'
    lines.append(f"    {zuo_men}为{zuo_ji}门，{zuo_star}为{zuo_star_ji}星")
    lines.append("")
    
    # 五行生克分析
    xiang_wx = GONG_WUXING.get(xiang_gong, '土')
    zuo_wx = GONG_WUXING.get(zuo_gong, '土')
    
    lines.append(f"  ◆ 向坐生克：向宫({xiang_bagua}{xiang_wx}) vs 坐宫({zuo_bagua}{zuo_wx})")
    
    shengke_result = ""
    if WUXING_KE.get(xiang_wx) == zuo_wx:
        shengke_result = "向克坐"
        shengke_desc = "事态压制己方"
        shengke_jixiong = "凶"
    elif WUXING_KE.get(zuo_wx) == xiang_wx:
        shengke_result = "坐克向"
        shengke_desc = "己方压制事态"
        shengke_jixiong = "先凶后吉"
    elif WUXING_SHENG.get(xiang_wx) == zuo_wx:
        shengke_result = "向生坐"
        shengke_desc = "事态耗泄己方"
        shengke_jixiong = "凶"
    elif WUXING_SHENG.get(zuo_wx) == xiang_wx:
        shengke_result = "坐生向"
        shengke_desc = "己方付出滋养事态"
        shengke_jixiong = "耗"
    elif xiang_wx == zuo_wx:
        shengke_result = "比和"
        shengke_desc = "势均力敌"
        shengke_jixiong = "平"
    else:
        shengke_result = "无特殊生克"
        shengke_desc = "五行关系平淡"
        shengke_jixiong = "平"
    
    lines.append(f"    {shengke_result} → {shengke_desc}（{shengke_jixiong}）")
    lines.append("")
    
    # 综合建议
    lines.append("  ◆ 综合建议：")
    
    # 计算该方向的综合得分
    score = 0
    if xiang_men in ['开', '休', '生']:
        score += 2
    elif xiang_men in ['死', '惊', '伤']:
        score -= 2
    
    if xiang_star in ['天辅', '天禽', '天心', '天任']:
        score += 1
    elif xiang_star in ['天蓬', '天芮', '天柱', '天英']:
        score -= 1
    
    if shengke_result == "坐克向":
        score += 3
    elif shengke_result == "向克坐":
        score -= 3
    elif shengke_result == "比和":
        score += 1
    
    # 向宫格局判断
    if '凶' in xiang_gexin or '破' in xiang_gexin or '逃' in xiang_gexin or '墓' in xiang_gexin:
        score -= 2
    if '吉' in xiang_gexin and '凶' not in xiang_gexin:
        score += 2
    
    # 坐宫格局判断
    if '凶' in zuo_gexin or '破' in zuo_gexin or '逃' in zuo_gexin or '墓' in zuo_gexin:
        score -= 1
    if '吉' in zuo_gexin and '凶' not in zuo_gexin:
        score += 1
    
    if score >= 4:
        lines.append(f"    ★ 面朝{xiang_dir}方向，格局上佳，适宜用事")
    elif score >= 1:
        lines.append(f"    ○ 面朝{xiang_dir}方向，格局尚可，可谨慎用事")
    elif score >= -1:
        lines.append(f"    △ 面朝{xiang_dir}方向，格局平平，宜观望")
    else:
        lines.append(f"    ✗ 面朝{xiang_dir}方向，格局不利，不宜用事")
    
    # 寻找更好的方向
    better_gongs = []
    for g in range(1, 10):
        if g == xiang_gong or g == zuo_gong:
            continue
        g_sheng = result['bashen'].get(g, '　')
        g_star = result['jiuxing'].get(g, '　')
        g_men = result['bamen'].get(g, '　')
        g_tgan = result['tianpan'].get(g, '　')
        g_dgan = result['dipan'].get(g, '　')
        
        g_score = 0
        if g_men in ['开', '休', '生']:
            g_score += 2
        elif g_men in ['死', '惊', '伤']:
            g_score -= 1
        
        if g_star in ['天辅', '天禽', '天心', '天任']:
            g_score += 1
        
        # 格局加分
        if g_tgan in SHIGAN_KEYING and g_dgan in SHIGAN_KEYING[g_tgan]:
            g_name, _ = SHIGAN_KEYING[g_tgan][g_dgan]
            if '吉' in g_name and '凶' not in g_name:
                g_score += 2
            if '凶' in g_name or '墓' in g_name:
                g_score -= 1
        
        # 三奇得使
        if g_tgan in ['乙', '丙', '丁'] and g_men in ['生', '开', '休']:
            g_score += 2
        
        better_gongs.append((g, g_score, g_men, g_star, DIRECTION_NAMES.get(g, ('?', '?'))[0]))
    
    # 排序找出最佳方向
    better_gongs.sort(key=lambda x: x[1], reverse=True)
    
    if better_gongs:
        best_g, best_score, best_men, best_star, best_dir = better_gongs[0]
        if best_score > score:
            lines.append(f"    → 建议转向{best_dir}方向（{best_star}+{best_men}），格局更佳")
    
    lines.append("")
    
    return '\n'.join(lines)


# ============== 用神分析 ==============

# 用神定义
YONGSHEN_MAP = {
    'career': {'name': '事业', 'shen': ['开门'], 'gan': '日干', 'desc': '开门代表事业，日干代表求测人'},
    'job': {'name': '求职', 'shen': ['开门'], 'gan': '日干', 'extra': '值符', 'desc': '开门为工作，值符为贵人'},
    'marriage': {'name': '婚姻', 'shen': ['六合'], 'gan': '日干', 'extra': '乙,庚', 'desc': '六合为婚姻，乙为女庚为男'},
    'love': {'name': '恋爱', 'shen': ['乙', '庚', '六合'], 'gan': '日干', 'desc': '乙庚为情感，六合为和合'},
    'wealth': {'name': '财运', 'shen': ['生门', '戊'], 'gan': '日干', 'desc': '戊为资本，生门为财利'},
    'health': {'name': '健康', 'shen': ['天芮', '死门'], 'gan': '日干', 'desc': '天芮为病星，死门为凶'},
    'travel': {'name': '出行', 'shen': ['驿马', '伤门'], 'gan': '日干', 'desc': '驿马为出行，伤门为动态'},
    'study': {'name': '学业', 'shen': ['天辅', '景门'], 'gan': '日干', 'desc': '天辅为文教，景门为文书'},
    'lawsuit': {'name': '官司', 'shen': ['惊门', '庚'], 'gan': '日干', 'extra': '值符', 'desc': '惊门为口舌，庚为阻隔'},
    'house': {'name': '买房', 'shen': ['生门'], 'gan': '戊', 'desc': '生门为房产，戊为资本'}
}

# 九星五行
JIUXING_WUXING = {1: '水', 2: '土', 3: '木', 4: '木', 5: '土', 6: '金', 7: '金', 8: '土', 9: '火'}

def get_yueling_wuxing(month: int) -> str:
    """获取月令五行"""
    if month in [2, 3, 4]:
        return '木'
    elif month in [5, 6, 7]:
        return '火'
    elif month in [8, 9, 10]:
        return '金'
    elif month in [11, 12, 1]:
        return '水'
    else:
        return '土'

def get_jiuxing_wangshuai(star_name: str, month: int) -> str:
    """九星旺衰判断"""
    star_idx = JIUXING.index(star_name) + 1 if star_name in JIUXING else 5
    star_wx = JIUXING_WUXING.get(star_idx, '土')
    yue_wx = get_yueling_wuxing(month)
    
    wx_order = {
        '木': ['木', '火', '金', '土', '水'],
        '火': ['火', '土', '水', '木', '金'],
        '土': ['土', '金', '木', '水', '火'],
        '金': ['金', '水', '木', '火', '土'],
        '水': ['水', '木', '火', '土', '金']
    }
    
    wang_order = ['旺', '相', '休', '囚', '死']
    order = wx_order.get(star_wx, ['土', '金', '木', '水', '火'])
    try:
        idx = order.index(yue_wx)
        return wang_order[idx]
    except ValueError:
        return '平'

def find_yongshen_gong(result: Dict, question: str) -> Optional[Dict]:
    """查找用神宫位"""
    if question not in YONGSHEN_MAP:
        return None
    
    ys = YONGSHEN_MAP[question]
    
    # 找日干宫
    day_gan = result['day_ganzhi'][0]
    day_gong = None
    for gong, gan in result['tianpan'].items():
        if gan == day_gan:
            day_gong = gong
            break
    if day_gong is None:
        day_gong = lujia_to_gong(day_gan)
    
    # 找用神符号宫
    shen_gongs = []
    for shen in ys['shen']:
        # 八门
        for gong, men in result['bamen'].items():
            if shen in men or men in shen:
                shen_gongs.append(gong)
        # 八神
        for gong, s in result['bashen'].items():
            if s == shen:
                shen_gongs.append(gong)
        # 天干
        for gong, t in result['tianpan'].items():
            if t == shen:
                shen_gongs.append(gong)
        # 九星
        for gong, s in result['jiuxing'].items():
            if s == shen or shen in s:
                shen_gongs.append(gong)
    
    shen_gongs = list(set(shen_gongs))
    
    return {'ys': ys, 'day_gong': day_gong, 'shen_gongs': shen_gongs}

def analyze_yongshen(result: Dict, question: str) -> str:
    """用神分析"""
    lines = []
    
    if question not in YONGSHEN_MAP:
        return ""
    
    ys_info = find_yongshen_gong(result, question)
    if ys_info is None:
        return ""
    
    ys = ys_info['ys']
    day_gong = ys_info['day_gong']
    shen_gongs = ys_info['shen_gongs']
    
    lines.append("")
    lines.append(f"【{ys['name']}分析】")
    lines.append(f"  用神：{','.join(ys['shen'])}（{ys['desc']}）")
    lines.append(f"  日干{result['day_ganzhi'][0]}落{DIRECTION_NAMES.get(day_gong, ('?','?'))[1]}{day_gong}宫")
    lines.append("")
    
    if not shen_gongs:
        lines.append("  ◆ 未找到用神宫位")
        lines.append("")
        return '\n'.join(lines)
    
    # 分析每个用神宫
    for gong in shen_gongs:
        dir_name, bagua = DIRECTION_NAMES.get(gong, ('?', '?'))
        shen = result['bashen'].get(gong, '　')
        star = result['jiuxing'].get(gong, '　')
        tgan = result['tianpan'].get(gong, '　')
        dgan = result['dipan'].get(gong, '　')
        men = result['bamen'].get(gong, '　')
        
        # 格局
        gexin_name, gexin_desc = "", ""
        if tgan in SHIGAN_KEYING and dgan in SHIGAN_KEYING[tgan]:
            gexin_name, gexin_desc = SHIGAN_KEYING[tgan][dgan]
        
        # 九星旺衰
        wangshuai = get_jiuxing_wangshuai(star, result['date'].month)
        
        # 八门吉凶
        men_ji = '吉' if men in ['开', '休', '生'] else ('凶' if men in ['死', '惊', '伤'] else '平')
        
        lines.append(f"  ◆ {bagua}{gong}宫（{dir_name}）")
        lines.append(f"    {tgan}+{dgan} · {star} · {men} · {shen}")
        if gexin_name:
            lines.append(f"    格局：{gexin_name}，{gexin_desc}")
        lines.append(f"    {men}为{men_ji}门，{star}在{result['date'].month}月为{get_yueling_wuxing(result['date'].month)}气，{star}处于{wangshuai}地")
        lines.append("")
    
    # 用神与日干生克
    if shen_gongs:
        main_sheng_gong = shen_gongs[0]
        sheng_wx = GONG_WUXING.get(main_sheng_gong, '土')
        day_wx = GONG_WUXING.get(day_gong, '土')
        
        lines.append("  ◆ 用神与日干生克")
        if WUXING_KE.get(sheng_wx) == day_wx:
            lines.append(f"    用神宫({bagua}{sheng_wx})克日干宫({DIRECTION_NAMES.get(day_gong,('?','?'))[1]}{day_wx})")
            lines.append(f"    → 事态压制自身，进展可能有阻")
        elif WUXING_KE.get(day_wx) == sheng_wx:
            lines.append(f"    日干宫({DIRECTION_NAMES.get(day_gong,('?','?'))[1]}{day_wx})克用神宫({bagua}{sheng_wx})")
            lines.append(f"    → 自身掌控事态，可稳步推进")
        elif sheng_wx == day_wx:
            lines.append(f"    用神宫与日干宫比和")
            lines.append(f"    → 势均力敌，协调顺畅")
        else:
            lines.append(f"    用神宫({bagua}{sheng_wx})与日干宫({DIRECTION_NAMES.get(day_gong,('?','?'))[1]}{day_wx})无特殊生克")
        
        lines.append("")
    
    # 综合建议
    lines.append("  ◆ 综合建议")
    
    # 计算得分
    score = 0
    for gong in shen_gongs:
        men = result['bamen'].get(gong, '　')
        star = result['jiuxing'].get(gong, '　')
        tgan = result['tianpan'].get(gong, '　')
        dgan = result['dipan'].get(gong, '　')
        
        if men in ['开', '休', '生']:
            score += 2
        elif men in ['死', '惊', '伤']:
            score -= 2
        
        if star in ['天辅', '天禽', '天心', '天任']:
            score += 1
        elif star in ['天蓬', '天芮', '天柱', '天英']:
            score -= 1
        
        wangshuai = get_jiuxing_wangshuai(star, result['date'].month)
        if wangshuai == '旺':
            score += 2
        elif wangshuai == '相':
            score += 1
        elif wangshuai == '休' or wangshuai == '囚':
            score -= 1
        elif wangshuai == '死':
            score -= 2
        
        if tgan in SHIGAN_KEYING and dgan in SHIGAN_KEYING.get(tgan, {}):
            name, _ = SHIGAN_KEYING[tgan][dgan]
            if '吉' in name and '凶' not in name:
                score += 2
            if '凶' in name or '墓' in name:
                score -= 2
    
    if score >= 5:
        lines.append(f"    ★ {ys['name']}格局大吉，宜积极进取")
    elif score >= 2:
        lines.append(f"    ○ {ys['name']}格局尚可，稳步发展")
    elif score >= -2:
        lines.append(f"    △ {ys['name']}格局平平，谨慎行事")
    else:
        lines.append(f"    ✗ {ys['name']}格局不利，宜静待时机")
    
    lines.append("")
    
    return '\n'.join(lines)


# ============== 年命分析 ==============

# 年命地支对应宫
NIANMING_ZHI_GONG = {
    '子': 1, '丑': 8, '寅': 8, '卯': 3, '辰': 4, '巳': 4,
    '午': 9, '未': 2, '申': 2, '酉': 7, '戌': 6, '亥': 6
}

def calc_nianming(birth_year: int) -> Dict:
    """计算年命"""
    year_ganzhi = calc_year_ganzhi(birth_year)
    nian_gan = year_ganzhi[0]
    nian_zhi = year_ganzhi[1]
    nian_gong = NIANMING_ZHI_GONG.get(nian_zhi, 5)
    
    return {
        'year_ganzhi': year_ganzhi,
        'nian_gan': nian_gan,
        'nian_zhi': nian_zhi,
        'nian_gong': nian_gong
    }

def analyze_nianming(result: Dict, birth_year: int) -> str:
    """年命分析"""
    lines = []
    
    if not birth_year:
        return ""
    
    nm = calc_nianming(birth_year)
    
    lines.append("")
    lines.append(f"【年命分析】")
    lines.append(f"  出生年份：{birth_year}年（{nm['year_ganzhi']}）")
    lines.append("")
    
    gong = nm['nian_gong']
    dir_name, bagua = DIRECTION_NAMES.get(gong, ('?', '?'))
    shen = result['bashen'].get(gong, '　')
    star = result['jiuxing'].get(gong, '　')
    tgan = result['tianpan'].get(gong, '　')
    dgan = result['dipan'].get(gong, '　')
    men = result['bamen'].get(gong, '　')
    
    # 格局
    gexin_name, gexin_desc = "", ""
    if tgan in SHIGAN_KEYING and dgan in SHIGAN_KEYING.get(tgan, {}):
        gexin_name, gexin_desc = SHIGAN_KEYING[tgan][dgan]
    
    # 九星旺衰
    wangshuai = get_jiuxing_wangshuai(star, result['date'].month)
    
    # 八门吉凶
    men_ji = '吉' if men in ['开', '休', '生'] else ('凶' if men in ['死', '惊', '伤'] else '平')
    
    lines.append(f"  ◆ 年命{bagua}{gong}宫（{dir_name}）")
    lines.append(f"    {tgan}+{dgan} · {star} · {men} · {shen}")
    if gexin_name:
        lines.append(f"    格局：{gexin_name}，{gexin_desc}")
    lines.append(f"    {men}为{men_ji}门，{star}在{result['date'].month}月为{wangshuai}地")
    lines.append("")
    
    # 与日干关系
    day_gan = result['day_ganzhi'][0]
    day_gong = None
    for g, gan in result['tianpan'].items():
        if gan == day_gan:
            day_gong = g
            break
    if day_gong is None:
        day_gong = lujia_to_gong(day_gan)
    
    day_dir, day_bagua = DIRECTION_NAMES.get(day_gong, ('?', '?'))
    nm_wx = GONG_WUXING.get(gong, '土')
    day_wx = GONG_WUXING.get(day_gong, '土')
    
    lines.append(f"  ◆ 年命与日干关系")
    lines.append(f"    年命{nm['nian_gan']}（{bagua}{nm_wx}）vs 日干{day_gan}（{day_bagua}{day_wx}）")
    
    if WUXING_KE.get(nm_wx) == day_wx:
        lines.append(f"    → 年命克日干：自身能量较强，但可能过于自我")
    elif WUXING_KE.get(day_wx) == nm_wx:
        lines.append(f"    → 日干克年命：外力制约较多，需主动突破")
    elif nm_wx == day_wx:
        lines.append(f"    → 比和：运势协调，贵人运佳")
    else:
        lines.append(f"    → 无特殊生克")
    
    lines.append("")
    
    return '\n'.join(lines)


# ============== 主函数 ==============

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='奇门遁甲排盘 - 时家拆补转盘法')
    parser.add_argument('--date', help='日期 YYYY-MM-DD', default=None)
    parser.add_argument('--time', help='时间 HH:MM', default=None)
    parser.add_argument('--face', help='面朝方位（如 northwest, 乾, 6）', default=None)
    parser.add_argument('--question', '--q', help='问题类型（career/job/wealth/health/marriage/love/study/travel/lawsuit/house）', default=None)
    parser.add_argument('--birth', '--b', help='出生年份', type=int, default=None)
    
    args = parser.parse_args()
    
    # 获取日期时间
    if args.date:
        date = datetime.datetime.strptime(args.date, '%Y-%m-%d').date()
    else:
        now = datetime.datetime.now()
        date = now.date()
    
    if args.time:
        hour = int(args.time.split(':')[0])
    else:
        now = datetime.datetime.now()
        hour = now.hour + 1  # 使用下一个时辰
    
    # 排盘
    result = qimen_pan(date, hour)
    
    # 输出
    output = format_output(result)
    print(output)
    
    # 面朝方位分析
    if args.face:
        face_gong = parse_face_direction(args.face)
        if face_gong is None:
            print(f"\n错误：无法解析面朝方位 '{args.face}'")
            print("支持的方位：north, southwest, east, southeast, center, northwest, west, northeast, south")
            print("或八卦名：坎, 坤, 震, 巽, 中, 乾, 兑, 艮, 离")
            print("或宫数：1-9")
        else:
            face_analysis = analyze_face_direction(result, face_gong)
            print(face_analysis)
    
    # 用神分析
    if args.question:
        yongshen_analysis = analyze_yongshen(result, args.question)
        print(yongshen_analysis)
    
    # 年命分析
    if args.birth:
        nianming_analysis = analyze_nianming(result, args.birth)
        print(nianming_analysis)

if __name__ == '__main__':
    main()
