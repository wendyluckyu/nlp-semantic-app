import streamlit as st

# 页面配置
st.set_page_config(
    page_title="深层语义分析系统",
    page_icon="🔬",
    layout="wide",
)

# CSS样式 — 蓝色主题
st.markdown(
    """
<style>
    .main-title {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1e40af;
        text-align: center;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.2rem;
        color: #64748b;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sense-card {
        background: #f8fafc;
        border-left: 4px solid #3b82f6;
        padding: 1rem 1.2rem;
        margin: 0.5rem 0;
        border-radius: 0.5rem;
    }
    .sense-card.selected {
        background: #dbeafe;
        border-left: 4px solid #1e40af;
    }
    .sense-title {
        font-weight: bold;
        color: #1e40af;
        font-size: 1.05rem;
    }
    .sense-def {
        color: #475569;
        margin-top: 0.3rem;
    }
    .role-tag {
        display: inline-block;
        padding: 0.45rem 0.85rem;
        margin: 0.3rem;
        border-radius: 0.5rem;
        font-weight: 600;
        font-size: 0.95rem;
    }
    .predicate-box {
        background: #fef3c7;
        border: 2px solid #f59e0b;
        padding: 0.8rem 1.2rem;
        border-radius: 0.5rem;
        text-align: center;
        font-size: 1.3rem;
        font-weight: bold;
        color: #92400e;
        margin-bottom: 1.5rem;
    }
    .stTabs [data-baseweb="tab-list"] button {
        font-size: 1.05rem;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ─── 标题 ────────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">🔬 深层语义分析系统</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">Week 5 · 词义消歧与语义角色标注</div>',
    unsafe_allow_html=True,
)

# ─── 预计算数据 ──────────────────────────────────────────────────────────

WORD_SENSES = {
    "苹果": {
        "苹果公司发布了新产品。": [
            {"义项": "苹果（科技公司）", "释义": "美国跨国科技公司，生产iPhone、Mac等产品", "概率": 0.95},
            {"义项": "苹果（水果）", "释义": "蔷薇科苹果属植物的果实", "概率": 0.05},
        ],
        "我今天买了一斤苹果。": [
            {"义项": "苹果（水果）", "释义": "蔷薇科苹果属植物的果实", "概率": 0.97},
            {"义项": "苹果（科技公司）", "释义": "美国跨国科技公司", "概率": 0.03},
        ],
    },
    "银行": {
        "我去银行取了一万块钱。": [
            {"义项": "银行（金融机构）", "释义": "经营货币信用业务的金融机构", "概率": 0.98},
            {"义项": "银行（河岸）", "释义": "河流两旁的陆地", "概率": 0.02},
        ],
        "河的银行上长满了芦苇。": [
            {"义项": "银行（河岸）", "释义": "河流两旁的陆地", "概率": 0.92},
            {"义项": "银行（金融机构）", "释义": "经营货币信用业务的金融机构", "概率": 0.08},
        ],
    },
    "打": {
        "他打了一个电话。": [
            {"义项": "打（拨打）", "释义": "拨通电话进行通话", "概率": 0.96},
            {"义项": "打（击打）", "释义": "用手或器具撞击物体", "概率": 0.04},
        ],
        "他打了小明一拳。": [
            {"义项": "打（击打）", "释义": "用手或器具撞击物体", "概率": 0.97},
            {"义项": "打（拨打）", "释义": "拨通电话进行通话", "概率": 0.03},
        ],
    },
}

SRL_RESULTS = {
    "张三昨天在北京给李四买了一本书。": {
        "谓词": "买",
        "角色": [
            ("张三", "A0（施事）", "#dbeafe"),
            ("昨天", "ARGM-TMP（时间）", "#fef3c7"),
            ("在北京", "ARGM-LOC（地点）", "#dcfce7"),
            ("给李四", "A2（受益者）", "#f3e8ff"),
            ("一本书", "A1（受事）", "#ffe4e6"),
        ],
    },
    "小明用筷子吃了一碗米饭。": {
        "谓词": "吃",
        "角色": [
            ("小明", "A0（施事）", "#dbeafe"),
            ("用筷子", "ARGM-MNR（方式）", "#fef3c7"),
            ("一碗米饭", "A1（受事）", "#ffe4e6"),
        ],
    },
}

# ─── 标签页 ──────────────────────────────────────────────────────────────

tab_wsd, tab_srl = st.tabs(["🔤 词义消歧（WSD）", "🏷️ 语义角色标注（SRL）"])

# ======================== 模块 1：词义消歧 ================================
with tab_wsd:
    st.subheader("词义消歧 Word Sense Disambiguation")
    st.markdown("输入一个句子和目标多义词，系统将判断该词在上下文中最可能的义项。")

    col_input, col_result = st.columns([1, 1])

    with col_input:
        wsd_sentence = st.text_area(
            "输入句子",
            value="苹果公司发布了新产品。",
            height=100,
            key="wsd_sent",
        )
        wsd_word = st.text_input("目标词", value="苹果", key="wsd_word")

        # 示例快捷按钮
        st.markdown("**快捷示例：**")
        examples_col1, examples_col2, examples_col3 = st.columns(3)
        with examples_col1:
            if st.button("苹果·科技", key="ex1"):
                st.session_state["wsd_sent"] = "苹果公司发布了新产品。"
                st.session_state["wsd_word"] = "苹果"
                st.rerun()
            if st.button("苹果·水果", key="ex2"):
                st.session_state["wsd_sent"] = "我今天买了一斤苹果。"
                st.session_state["wsd_word"] = "苹果"
                st.rerun()
        with examples_col2:
            if st.button("银行·金融", key="ex3"):
                st.session_state["wsd_sent"] = "我去银行取了一万块钱。"
                st.session_state["wsd_word"] = "银行"
                st.rerun()
            if st.button("银行·河岸", key="ex4"):
                st.session_state["wsd_sent"] = "河的银行上长满了芦苇。"
                st.session_state["wsd_word"] = "银行"
                st.rerun()
        with examples_col3:
            if st.button("打·拨打", key="ex5"):
                st.session_state["wsd_sent"] = "他打了一个电话。"
                st.session_state["wsd_word"] = "打"
                st.rerun()
            if st.button("打·击打", key="ex6"):
                st.session_state["wsd_sent"] = "他打了小明一拳。"
                st.session_state["wsd_word"] = "打"
                st.rerun()

        run_wsd = st.button("🔍 词义消歧", type="primary", use_container_width=True)

    with col_result:
        if run_wsd:
            word = wsd_word.strip()
            sentence = wsd_sentence.strip()

            if word not in WORD_SENSES:
                st.warning(f"目标词 **{word}** 不在预置词典中，请尝试：苹果 / 银行 / 打")
            elif sentence not in WORD_SENSES[word]:
                st.warning(f"句子不在 **{word}** 的预置语料中，请使用快捷示例。")
            else:
                senses = WORD_SENSES[word][sentence]
                st.markdown(f"**目标词：**`{word}`　　**上下文：**{sentence}")
                st.divider()
                for idx, s in enumerate(senses):
                    is_top = idx == 0
                    css_cls = "sense-card selected" if is_top else "sense-card"
                    badge = "✅ 最佳义项" if is_top else ""
                    st.markdown(
                        f'<div class="{css_cls}">'
                        f'<span class="sense-title">{s["义项"]}</span> {badge}<br>'
                        f'<span class="sense-def">{s["释义"]}</span>'
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                    st.progress(s["概率"], text=f"置信度 {s['概率']:.0%}")

# ======================== 模块 2：语义角色标注 ==============================
with tab_srl:
    st.subheader("语义角色标注 Semantic Role Labeling")
    st.markdown("输入一个句子，系统将识别谓词并标注各个语义角色。")

    col_in, col_out = st.columns([1, 1])

    with col_in:
        srl_sentence = st.text_area(
            "输入句子",
            value="张三昨天在北京给李四买了一本书。",
            height=100,
            key="srl_sent",
        )

        st.markdown("**快捷示例：**")
        sc1, sc2 = st.columns(2)
        with sc1:
            if st.button("张三买书", key="srl_ex1"):
                st.session_state["srl_sent"] = "张三昨天在北京给李四买了一本书。"
                st.rerun()
        with sc2:
            if st.button("小明吃饭", key="srl_ex2"):
                st.session_state["srl_sent"] = "小明用筷子吃了一碗米饭。"
                st.rerun()

        run_srl = st.button("🏷️ 语义角色标注", type="primary", use_container_width=True)

    with col_out:
        if run_srl:
            sent = srl_sentence.strip()
            if sent not in SRL_RESULTS:
                st.warning("该句子不在预置语料中，请使用快捷示例。")
            else:
                result = SRL_RESULTS[sent]
                # 谓词
                st.markdown(
                    f'<div class="predicate-box">谓词：{result["谓词"]}</div>',
                    unsafe_allow_html=True,
                )
                # 角色标签
                st.markdown("**语义角色：**")
                tags_html = ""
                for text, role, color in result["角色"]:
                    tags_html += (
                        f'<span class="role-tag" style="background:{color}">'
                        f"<b>{text}</b><br>"
                        f'<small style="color:#475569">{role}</small>'
                        f"</span>"
                    )
                st.markdown(tags_html, unsafe_allow_html=True)

                # 表格形式
                st.divider()
                st.markdown("**详细角色表：**")
                table_data = [
                    {"成分": text, "语义角色": role}
                    for text, role, _ in result["角色"]
                ]
                st.table(table_data)
