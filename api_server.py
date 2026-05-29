#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
韩语字幕分析 API 服务 - V1（Okt + 本地词典）
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import uvicorn

# ============================================================
# 本地词典（可随时扩充）
# ============================================================
DICT = {
    # 人称
    "나": "我", "너": "你", "그": "他", "그녀": "她",
    "우리": "我们", "저희": "我们(谦称)", "너희": "你们",

    # 指示代词
    "이": "这", "그": "那", "저": "那(远处)",
    "이것": "这个", "그것": "那个", "저것": "那个",
    "여기": "这里", "거기": "那里", "저기": "那边",

    # 助词
    "은": "主题助词", "는": "主题助词",
    "이": "主格助词", "가": "主格助词",
    "을": "宾格助词", "를": "宾格助词",
    "의": "的",
    "에": "在/到", "에서": "在(地点)/从",
    "로": "向/用", "으로": "向/用",
    "와": "和", "과": "和", "하고": "和",
    "부터": "从", "까지": "到",
    "도": "也", "만": "只/仅",
    "처럼": "像", "같이": "一起",

    # 动词
    "가다": "去", "오다": "来", "살다": "生活/居住",
    "보다": "看", "듣다": "听", "말하다": "说", "읽다": "读", "쓰다": "写",
    "먹다": "吃", "마시다": "喝", "자다": "睡", "일어나다": "起床",
    "사다": "买", "팔다": "卖", "만들다": "制作",
    "열다": "打开", "닫다": "关闭", "넣다": "放入",
    "시작하다": "开始", "끝나다": "结束", "기다리다": "等待",
    "생각하다": "思考", "알다": "知道", "모르다": "不知道",
    "좋아하다": "喜欢", "싫어하다": "讨厌", "사랑하다": "爱",
    "웃다": "笑", "울다": "哭", "달리다": "跑", "걷다": "走",
    "잡다": "抓", "던지다": "扔", "찾다": "寻找", "놓다": "放",
    "하다": "做", "되다": "成为",

    # 形容词
    "좋다": "好", "나쁘다": "坏", "크다": "大", "작다": "小",
    "많다": "多", "적다": "少", "높다": "高", "낮다": "低",
    "길다": "长", "짧다": "短", "넓다": "宽", "좁다": "窄",
    "덥다": "热", "춥다": "冷", "맵다": "辣", "달다": "甜", "쓰다": "苦",
    "예쁘다": "漂亮", "아름답다": "美丽", "멋있다": "帅气",
    "똑똑하다": "聪明", "착하다": "善良", "친절하다": "亲切",
    "슬프다": "悲伤", "기쁘다": "高兴", "화나다": "生气",
    "배고프다": "饿", "목마르다": "渴", "피곤하다": "累",

    # 名词 - 人物
    "사람": "人", "남자": "男人", "여자": "女人", "아이": "孩子",
    "친구": "朋友", "가족": "家庭", "엄마": "妈妈", "아빠": "爸爸",
    "형": "哥(男)", "오빠": "哥(女)", "누나": "姐(男)", "언니": "姐(女)",
    "선생님": "老师", "학생": "学生", "의사": "医生", "경찰": "警察",
    "회사원": "公司职员", "주인": "主人",

    # 名词 - 场所/事物
    "집": "家", "학교": "学校", "회사": "公司", "병원": "医院",
    "식당": "餐厅", "가게": "商店", "공원": "公园", "길": "路",
    "음식": "食物", "물": "水", "밥": "饭", "고기": "肉", "생선": "鱼",
    "과일": "水果", "채소": "蔬菜", "빵": "面包", "우유": "牛奶",
    "커피": "咖啡", "차": "茶/车", "술": "酒",
    "책": "书", "가방": "包", "옷": "衣服", "신발": "鞋",
    "돈": "钱", "시간": "时间", "이름": "名字", "나이": "年龄",

    # 名词 - 动物/自然
    "여우": "狐狸", "고양이": "猫", "개": "狗", "새": "鸟",
    "하늘": "天空", "땅": "大地", "바다": "大海", "산": "山", "나무": "树",

    # 时间
    "오늘": "今天", "내일": "明天", "어제": "昨天",
    "아침": "早上", "점심": "中午", "저녁": "晚上", "밤": "夜晚",
    "주": "周", "달": "月", "년": "年",
    "지금": "现在", "나중에": "以后", "전에": "之前",

    # 颜色
    "빨간": "红色的", "파란": "蓝色的", "초록": "绿色的",
    "노란": "黄色的", "검정": "黑色的", "하양": "白色的",
    "주황": "橙色的", "보라": "紫色的", "분홍": "粉色的", "회색": "灰色的",

    # 连接词/副词
    "그리고": "而且", "그래서": "所以", "하지만": "但是",
    "그런데": "不过", "왜냐하면": "因为", "그러면": "那么",
    "아주": "非常", "정말": "真的", "너무": "太", "조금": "一点点",
    "많이": "很多", "빨리": "快速地", "천천히": "慢慢地",
    "함께": "一起", "따로": "单独", "다시": "再次",
    "아직": "还/仍然", "벌써": "已经", "거의": "几乎",

    # 疑问词
    "무엇": "什么", "누구": "谁", "어디": "哪里", "언제": "什么时候",
    "왜": "为什么", "어떻게": "怎么", "몇": "几",

    # 数字
    "하나": "一", "둘": "二", "셋": "三", "넷": "四", "다섯": "五",
    "여섯": "六", "일곱": "七", "여덟": "八", "아홉": "九", "열": "十",
    "일": "一", "이": "二", "삼": "三", "사": "四", "오": "五",
    "육": "六", "칠": "七", "팔": "八", "구": "九", "십": "十",
}

# ============================================================
# FastAPI 应用
# ============================================================
app = FastAPI(title="韩语字幕分析API", version="1.0.0")

# 允许跨域（浏览器插件需要）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    sentence: str


class AnalyzeResponse(BaseModel):
    success: bool
    original: str
    analysis: List[Dict[str, str]]
    error: Optional[str] = None


tagger = None


@app.on_event("startup")
async def startup():
    global tagger
    print("=" * 50)
    print("🚀 启动韩语字幕分析API V1")
    print("=" * 50)

    try:
        from konlpy.tag import Okt
        tagger = Okt()
        print("✅ 分词器: Okt (Open Korean Text)")
        print(f"📚 词典词条: {len(DICT)} 个")
        print("=" * 50)
        print("📍 API地址: http://localhost:8000")
        print("📍 文档地址: http://localhost:8000/docs")
        print("=" * 50)
    except Exception as e:
        print(f"❌ 初始化失败: {e}")


@app.get("/")
async def root():
    return {
        "name": "韩语字幕分析API",
        "version": "1.0.0",
        "status": "running",
        "dict_size": len(DICT)
    }


@app.get("/health")
async def health():
    return {"status": "ok", "tagger_ready": tagger is not None}


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest):
    """分析单个韩语句子"""
    global tagger

    if not tagger:
        return AnalyzeResponse(
            success=False,
            original=request.sentence,
            analysis=[],
            error="分词器未就绪"
        )

    sentence = request.sentence.strip()
    if not sentence:
        return AnalyzeResponse(success=True, original="", analysis=[])

    try:
        # 1. 分词
        tokens = tagger.morphs(sentence)

        # 2. 查词典
        results = []
        for token in tokens:
            # 跳过标点和空格
            if token in ['.', ',', '!', '?', '~', '·', ' ', '']:
                continue

            # 查词典
            if token in DICT:
                meaning = DICT[token]
            else:
                meaning = "[未收录]"

            results.append({
                "text": token,
                "meaning": meaning
            })

        return AnalyzeResponse(
            success=True,
            original=sentence,
            analysis=results
        )

    except Exception as e:
        return AnalyzeResponse(
            success=False,
            original=sentence,
            analysis=[],
            error=str(e)
        )


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)