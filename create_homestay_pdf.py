# -*- coding: utf-8 -*-
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white, black
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph
import os

# 注册中文字体 - 使用系统自带字体
def register_chinese_font():
    """注册中文字体"""
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",      # 微软雅黑
        "C:/Windows/Fonts/simhei.ttf",    # 黑体
        "C:/Windows/Fonts/simsun.ttc",    # 宋体
    ]

    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                return 'ChineseFont'
            except:
                continue

    # 如果没有找到中文字体，使用默认字体
    return 'Helvetica'

def create_pdf(filename):
    """创建民宿宣发PDF"""

    # 注册字体
    chinese_font = register_chinese_font()

    # 创建PDF画布
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    # 定义颜色方案 - 草原主题
    grass_green = HexColor('#4A7C59')      # 草原绿
    sky_blue = HexColor('#87CEEB')         # 天空蓝
    warm_orange = HexColor('#E67E22')      # 温暖橙
    earth_brown = HexColor('#8B4513')      # 大地棕
    cream = HexColor('#FFF8DC')            # 奶油色
    dark_green = HexColor('#2C5530')       # 深绿

    # ========== 第一页：封面 ==========
    # 背景渐变效果（使用矩形模拟）
    c.setFillColor(grass_green)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # 装饰元素 - 草原波浪
    c.setFillColor(dark_green)
    c.setStrokeColor(dark_green)
    path = c.beginPath()
    path.moveTo(0, 100)
    path.curveTo(50, 120, 150, 80, 250, 100)
    path.curveTo(350, 120, 450, 80, width, 100)
    path.lineTo(width, 0)
    path.lineTo(0, 0)
    path.close()
    c.drawPath(path, fill=1, stroke=0)

    # 标题区域背景
    c.setFillColor(white)
    c.roundRect(2*cm, height - 15*cm, width - 4*cm, 10*cm, 1*cm, fill=1, stroke=0)

    # 主标题
    c.setFillColor(grass_green)
    c.setFont(chinese_font, 42)
    c.drawCentredString(width/2, height - 8*cm, "额吉的草原")

    # 副标题
    c.setFillColor(warm_orange)
    c.setFont(chinese_font, 18)
    c.drawCentredString(width/2, height - 10*cm, "夏日亲子草原探险之旅")

    # 标语
    c.setFillColor(earth_brown)
    c.setFont(chinese_font, 14)
    c.drawCentredString(width/2, height - 12*cm, "—— 让童年与草原相遇 ——")

    # 关键词标签
    keywords = ["夏天", "草原", "亲子", "越野车", "专属旅拍", "私人牧场"]
    c.setFont(chinese_font, 11)
    start_x = 3*cm
    y_pos = height - 18*cm

    for i, keyword in enumerate(keywords):
        x_pos = start_x + (i % 3) * 5*cm
        if i == 3:
            y_pos = height - 19.5*cm
            x_pos = start_x
        c.setFillColor(warm_orange)
        c.roundRect(x_pos, y_pos, 4*cm, 0.8*cm, 0.3*cm, fill=1, stroke=0)
        c.setFillColor(white)
        c.drawCentredString(x_pos + 2*cm, y_pos + 0.2*cm, keyword)

    # 底部联系信息
    c.setFillColor(white)
    c.setFont(chinese_font, 10)
    c.drawCentredString(width/2, 3*cm, "扫码关注我们，开启草原之旅")

    # ========== 第二页：品牌故事 ==========
    c.showPage()

    # 背景色
    c.setFillColor(cream)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # 顶部装饰条
    c.setFillColor(grass_green)
    c.rect(0, height - 3*cm, width, 3*cm, fill=1, stroke=0)

    # 页面标题
    c.setFillColor(white)
    c.setFont(chinese_font, 24)
    c.drawCentredString(width/2, height - 2*cm, "品牌故事")

    # 故事内容
    c.setFillColor(black)
    c.setFont(chinese_font, 12)

    story_lines = [
        "在内蒙古辽阔的草原深处，",
        "有一片被额吉（母亲）守护的净土。",
        "",
        "这里没有城市的喧嚣，",
        "只有风吹草低的低语和骏马的嘶鸣。",
        "",
        "额吉的草原，源于一位母亲对孩子的承诺——",
        "让每个来到这里的孩子，",
        "都能感受到草原母亲的温暖拥抱。",
        "",
        "我们不仅仅是一家民宿，",
        "更是孩子们探索自然、释放天性的乐园。"
    ]

    y_pos = height - 5*cm
    for line in story_lines:
        c.drawCentredString(width/2, y_pos, line)
        y_pos -= 0.6*cm

    # 特色图标区域
    c.setFillColor(grass_green)
    c.setFont(chinese_font, 14)
    c.drawCentredString(width/2, height - 14*cm, "我们的承诺")

    # 三个核心价值
    values = [
        ("自然纯粹", "原生态草原体验"),
        ("亲子时光", "陪伴是最好的礼物"),
        ("独家资源", "专属定制服务")
    ]

    x_positions = [4*cm, 10.5*cm, 17*cm]
    for i, (title, subtitle) in enumerate(values):
        # 圆形背景
        c.setFillColor(grass_green)
        c.circle(x_positions[i], height - 17*cm, 1.2*cm, fill=1, stroke=0)
        # 标题
        c.setFillColor(white)
        c.setFont(chinese_font, 11)
        c.drawCentredString(x_positions[i], height - 17.3*cm, title)
        # 副标题
        c.setFillColor(earth_brown)
        c.setFont(chinese_font, 9)
        c.drawCentredString(x_positions[i], height - 18.5*cm, subtitle)

    # ========== 第三页：核心体验 ==========
    c.showPage()

    # 背景
    c.setFillColor(cream)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # 顶部装饰
    c.setFillColor(grass_green)
    c.rect(0, height - 3*cm, width, 3*cm, fill=1, stroke=0)

    c.setFillColor(white)
    c.setFont(chinese_font, 24)
    c.drawCentredString(width/2, height - 2*cm, "夏日核心体验")

    # 夏季特色
    summer_features = [
        {
            "title": "草原越野探险",
            "desc": "专业越野车带队穿越草原腹地",
            "detail": "探索无人秘境，感受速度与激情"
        },
        {
            "title": "专属私人牧场",
            "desc": "独家资源，不对外开放",
            "detail": "专属于您的私密草原空间"
        },
        {
            "title": "亲子互动时光",
            "desc": "骑马、射箭、搭建蒙古包",
            "detail": "让孩子在游戏中了解草原文化"
        },
        {
            "title": "专属旅拍服务",
            "desc": "专业摄影师全程跟拍",
            "detail": "定格每一个温馨瞬间"
        }
    ]

    y_start = height - 5*cm
    for i, feature in enumerate(summer_features):
        # 卡片背景
        c.setFillColor(white)
        c.roundRect(2*cm, y_start - 3.5*cm, width - 4*cm, 3.3*cm, 0.5*cm, fill=1, stroke=0)

        # 编号圆圈
        c.setFillColor(warm_orange)
        c.circle(3.5*cm, y_start - 1.8*cm, 0.6*cm, fill=1, stroke=0)
        c.setFillColor(white)
        c.setFont(chinese_font, 14)
        c.drawCentredString(3.5*cm, y_start - 2*cm, str(i + 1))

        # 标题
        c.setFillColor(grass_green)
        c.setFont(chinese_font, 16)
        c.drawString(5*cm, y_start - 1.5*cm, feature["title"])

        # 描述
        c.setFillColor(black)
        c.setFont(chinese_font, 11)
        c.drawString(5*cm, y_start - 2.3*cm, feature["desc"])

        # 详细说明
        c.setFillColor(HexColor('#666666'))
        c.setFont(chinese_font, 10)
        c.drawString(5*cm, y_start - 3*cm, feature["detail"])

        y_start -= 4.2*cm

    # ========== 第四页：独家资源详解 ==========
    c.showPage()

    # 背景
    c.setFillColor(cream)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # 顶部装饰
    c.setFillColor(warm_orange)
    c.rect(0, height - 3*cm, width, 3*cm, fill=1, stroke=0)

    c.setFillColor(white)
    c.setFont(chinese_font, 24)
    c.drawCentredString(width/2, height - 2*cm, "独家资源")

    # 左侧：专属旅拍
    c.setFillColor(white)
    c.roundRect(1.5*cm, height - 12*cm, 7.5*cm, 8*cm, 0.5*cm, fill=1, stroke=0)

    c.setFillColor(warm_orange)
    c.setFont(chinese_font, 16)
    c.drawCentredString(5.25*cm, height - 5*cm, "专属旅拍")

    c.setFillColor(black)
    c.setFont(chinese_font, 10)
    photo_content = [
        "• 专业摄影师全程跟随",
        "• 草原日出/日落主题拍摄",
        "• 亲子写真定制",
        "• 蒙古族服饰体验拍摄",
        "• 无人机航拍",
        "• 底片全送+精修20张",
        "",
        "留住美好瞬间",
        "让回忆永恒"
    ]
    y = height - 6.5*cm
    for line in photo_content:
        c.drawCentredString(5.25*cm, y, line)
        y -= 0.55*cm

    # 右侧：专属私人牧场
    c.setFillColor(white)
    c.roundRect(10*cm, height - 12*cm, 7.5*cm, 8*cm, 0.5*cm, fill=1, stroke=0)

    c.setFillColor(grass_green)
    c.setFont(chinese_font, 16)
    c.drawCentredString(13.75*cm, height - 5*cm, "专属私人牧场")

    c.setFillColor(black)
    c.setFont(chinese_font, 10)
    ranch_content = [
        "• 500亩专属草原区域",
        "• 独立营地区域",
        "• 私人观星露台",
        "• 牧民生活体验",
        "• 挤牛奶/喂小羊",
        "• 草原野餐派对",
        "",
        "不对外开放",
        "只属于您的草原"
    ]
    y = height - 6.5*cm
    for line in ranch_content:
        c.drawCentredString(13.75*cm, y, line)
        y -= 0.55*cm

    # 底部亮点
    c.setFillColor(dark_green)
    c.setFont(chinese_font, 12)
    c.drawCentredString(width/2, 5*cm, "真正的独家资源 · 不与他人共享")

    c.setFillColor(warm_orange)
    c.setFont(chinese_font, 11)
    c.drawCentredString(width/2, 4*cm, "每期限量接待 · 先到先得")

    # ========== 第五页：行程亮点 ==========
    c.showPage()

    # 背景
    c.setFillColor(sky_blue)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # 草地装饰
    c.setFillColor(grass_green)
    c.rect(0, 0, width, 4*cm, fill=1, stroke=0)

    # 标题区
    c.setFillColor(white)
    c.roundRect(2*cm, height - 6*cm, width - 4*cm, 4*cm, 0.5*cm, fill=1, stroke=0)

    c.setFillColor(grass_green)
    c.setFont(chinese_font, 28)
    c.drawCentredString(width/2, height - 4*cm, "三天两晚行程亮点")

    c.setFillColor(earth_brown)
    c.setFont(chinese_font, 12)
    c.drawCentredString(width/2, height - 5*cm, "精心设计的亲子草原体验")

    # 日程卡片
    schedule = [
        {
            "day": "Day 1",
            "title": "草原初见",
            "items": ["欢迎仪式·献哈达", "入住特色蒙古包", "草原日落野餐", "星空篝火晚会"]
        },
        {
            "day": "Day 2",
            "title": "深度探索",
            "items": ["越野车穿越草原", "私人牧场亲子时光", "专属旅拍时刻", "蒙古族文化体验"]
        },
        {
            "day": "Day 3",
            "title": "美好告别",
            "items": ["草原日出观赏", "骑马体验", "牧民家访", "温馨返程"]
        }
    ]

    x_start = 2.5*cm
    for i, day_schedule in enumerate(schedule):
        # 卡片
        c.setFillColor(white)
        c.roundRect(x_start + i * 5.5*cm, height - 16*cm, 5*cm, 8*cm, 0.4*cm, fill=1, stroke=0)

        # 天数标签
        c.setFillColor(warm_orange)
        c.roundRect(x_start + i * 5.5*cm + 0.5*cm, height - 9*cm, 4*cm, 1*cm, 0.3*cm, fill=1, stroke=0)
        c.setFillColor(white)
        c.setFont(chinese_font, 12)
        c.drawCentredString(x_start + i * 5.5*cm + 2.5*cm, height - 9.3*cm, day_schedule["day"])

        # 标题
        c.setFillColor(grass_green)
        c.setFont(chinese_font, 14)
        c.drawCentredString(x_start + i * 5.5*cm + 2.5*cm, height - 10.5*cm, day_schedule["title"])

        # 项目
        c.setFillColor(black)
        c.setFont(chinese_font, 9)
        y = height - 12*cm
        for item in day_schedule["items"]:
            c.drawCentredString(x_start + i * 5.5*cm + 2.5*cm, y, item)
            y -= 0.8*cm

    # ========== 第六页：联系我们 ==========
    c.showPage()

    # 背景渐变效果
    c.setFillColor(grass_green)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # 中央白色卡片
    c.setFillColor(white)
    c.roundRect(3*cm, 5*cm, width - 6*cm, height - 10*cm, 1*cm, fill=1, stroke=0)

    # 标题
    c.setFillColor(grass_green)
    c.setFont(chinese_font, 32)
    c.drawCentredString(width/2, height - 6*cm, "额吉的草原")

    c.setFillColor(warm_orange)
    c.setFont(chinese_font, 16)
    c.drawCentredString(width/2, height - 7.5*cm, "期待与您相遇")

    # 联系信息
    c.setFillColor(black)
    c.setFont(chinese_font, 12)

    contact_info = [
        ("咨询电话", "400-XXX-XXXX"),
        ("微信咨询", "ejicaoYuan2024"),
        ("地址", "内蒙古锡林郭勒盟"),
        ("营业时间", "每年5月-10月")
    ]

    y = height - 10*cm
    for label, value in contact_info:
        c.setFillColor(grass_green)
        c.setFont(chinese_font, 11)
        c.drawString(5*cm, y, label + "：")
        c.setFillColor(black)
        c.setFont(chinese_font, 11)
        c.drawString(8*cm, y, value)
        y -= 1.2*cm

    # 温馨提示
    c.setFillColor(earth_brown)
    c.setFont(chinese_font, 10)
    c.drawCentredString(width/2, height - 15*cm, "温馨提示：夏季为旺季，建议提前一个月预约")

    # 底部口号
    c.setFillColor(white)
    c.setFont(chinese_font, 14)
    c.drawCentredString(width/2, 3*cm, "这个夏天，带孩子来草原撒欢吧！")

    # 保存PDF
    c.save()
    print(f"PDF已成功创建：{filename}")

if __name__ == "__main__":
    create_pdf("额吉的草原-民宿宣发.pdf")