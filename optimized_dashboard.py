import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 设置页面配置
st.set_page_config(
    page_title="股票数字化转型指数仪表盘",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 添加标题和描述
st.title("📈 股票数字化转型指数仪表盘")
st.markdown("基于合并后的年报数据和行业分类，展示上市公司数字化转型情况")

# 优化数据加载
@st.cache_data(show_spinner="正在加载数据...")
def load_data():
    df = pd.read_excel('合并后的文件.xlsx')
    # 将股票代码转换为6位数字格式，不足6位的前面补零
    df['股票代码'] = df['股票代码'].astype(str).str.zfill(6)
    return df

# 加载数据
try:
    df = load_data()
    st.success(f"✅ 数据加载成功！共 {len(df):,} 条记录")
except Exception as e:
    st.error(f"❌ 数据加载失败: {str(e)}")
    st.stop()

# 显示数据概览
st.subheader("数据概览")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("总记录数", f"{len(df):,}")
with col2:
    st.metric("上市公司数量", df["股票代码"].nunique())
with col3:
    st.metric("年份范围", f"{df['年份'].min()}-{df['年份'].max()}")
with col4:
    st.metric("行业数量", df["行业代码"].nunique())

# 侧边栏筛选器
st.sidebar.header("筛选条件")

# 股票代码搜索
stock_code = st.sidebar.text_input(
    "搜索股票代码",
    placeholder="输入股票代码，如：600000"
)

# 年份筛选
year_list = sorted(df["年份"].unique())
selected_years = st.sidebar.multiselect(
    "选择年份",
    year_list,
    default=None  # 默认不选择年份
)

# 企业名称搜索
company_name = st.sidebar.text_input(
    "搜索企业名称",
    placeholder="输入企业名称，如：浦发银行"
)

# 数据筛选逻辑
filtered_df = df.copy()

# 年份筛选
if selected_years:
    filtered_df = filtered_df[filtered_df["年份"].isin(selected_years)]
    st.sidebar.info(f"已筛选 {len(selected_years)} 个年份")

# 股票代码筛选
if stock_code:
    filtered_df = filtered_df[filtered_df["股票代码"].astype(str).str.contains(stock_code)]

# 企业名称筛选
if company_name:
    filtered_df = filtered_df[filtered_df["企业名称"].str.contains(company_name, case=False)]

# 显示筛选结果
st.subheader("筛选结果")

if len(filtered_df) == 0:
    st.warning("⚠️ 没有找到符合条件的数据！")
    st.info("提示：\n1. 尝试调整筛选条件\n2. 检查输入的股票代码或企业名称是否正确")
    
    # 显示前几行原始数据作为示例
    st.subheader("数据示例")
    st.write("原始数据的前10行：")
    st.dataframe(df.head(10), use_container_width=True)
    
    st.stop()
else:
    st.success(f"找到 {len(filtered_df):,} 条符合条件的数据")

# 数据表格展示
st.subheader("数据表格")

# 优化显示列的选择
available_columns = df.columns.tolist()
# 默认显示重要列
default_columns = ["股票代码", "企业名称", "年份", "行业名称", "数字化转型指数", "技术维度", "应用维度"]
# 确保默认列都在可用列中
safe_default_columns = [col for col in default_columns if col in available_columns]

# 选择要显示的列
display_columns = st.multiselect(
    "选择要显示的列",
    available_columns,
    default=safe_default_columns
)

# 限制显示行数以提高性能
max_rows_to_show = st.selectbox(
    "选择显示行数",
    [10, 50, 100, "全部"],
    index=0
)

if max_rows_to_show == "全部":
    st.dataframe(filtered_df[display_columns], use_container_width=True)
else:
    st.dataframe(filtered_df[display_columns].head(max_rows_to_show), use_container_width=True)
    st.caption(f"显示前 {max_rows_to_show} 行，共 {len(filtered_df)} 行数据")

# 数据可视化部分
st.subheader("数据可视化")

# 选择可视化类型
chart_type = st.selectbox(
    "选择图表类型",
    ["年度趋势分析", "行业对比分析", "词频分析", "数字化转型指数分布"]
)

# 年度趋势分析
if chart_type == "年度趋势分析":
    st.write("### 年度数字化转型指数趋势")
    
    # 使用原始数据集生成完整趋势图，显示所有年份
    trend_data = df.groupby("年份").agg({
        "数字化转型指数": "mean",
        "技术维度": "mean",
        "应用维度": "mean"
    }).reset_index()
    
    if len(trend_data) > 0:
        # 创建折线图
        fig = px.line(
            trend_data,
            x="年份",
            y=["数字化转型指数", "技术维度", "应用维度"],
            title="年度数字化转型指数趋势",
            labels={"value": "指数值", "variable": "指标类型"},
            markers=True
        )
        
        # 如果选择了单个年份，对该年份进行特殊标记
        if len(selected_years) == 1:
            selected_year = selected_years[0]
            # 为选择的年份添加红色标记点
            for trace in fig.data:
                # 找到选择年份的数据点
                year_idx = trend_data[trend_data["年份"] == selected_year].index[0]
                # 添加红色标记点
                fig.add_trace(
                    go.Scatter(
                        x=[selected_year],
                        y=[trace.y[year_idx]],
                        mode='markers',
                        marker=dict(size=12, color='red', symbol='star'),
                        name=f"{selected_year}年（已选择）",
                        showlegend=False
                    )
                )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("没有足够的数据生成趋势图")

# 行业对比分析
elif chart_type == "行业对比分析":
    st.write("### 行业数字化转型指数对比")
    
    # 按行业分组计算平均值
    industry_data = filtered_df.groupby("行业名称").agg({
        "数字化转型指数": "mean"
    }).reset_index()
    
    # 只显示有行业名称的数据
    industry_data = industry_data.dropna(subset=["行业名称"])
    
    if len(industry_data) > 0:
        # 排序并取前20个行业
        industry_data = industry_data.sort_values("数字化转型指数", ascending=False).head(20)
        
        # 创建柱状图
        fig = px.bar(
            industry_data,
            x="行业名称",
            y="数字化转型指数",
            title="各行业数字化转型指数对比（前20名）",
            labels={"数字化转型指数": "平均数字化转型指数"},
            color="数字化转型指数",
            color_continuous_scale=px.colors.sequential.Viridis
        )
        
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("没有足够的行业数据生成对比图")
        st.info("提示：2022-2023年数据无行业分类")

# 词频分析
elif chart_type == "词频分析":
    st.write("### 数字技术词频分析")
    
    # 选择词频类型
    word_freq_type = st.radio(
        "选择词频类型",
        ["人工智能词频数", "大数据词频数", "云计算词频数", "区块链词频数", "数字技术运用词频数"]
    )
    
    # 使用原始数据集生成完整趋势图，显示所有年份
    word_freq_data = df.groupby("年份").agg({
        word_freq_type: "mean"
    }).reset_index()
    
    if len(word_freq_data) > 0:
        # 创建柱状图
        fig = px.bar(
            word_freq_data,
            x="年份",
            y=word_freq_type,
            title=f"年度{word_freq_type}趋势",
            labels={word_freq_type: "平均词频数"},
            color=word_freq_type,
            color_continuous_scale=px.colors.sequential.Blues
        )
        
        # 如果选择了单个年份，对该年份进行特殊标记
        if len(selected_years) == 1:
            selected_year = selected_years[0]
            # 为选择的年份添加红色边框
            fig.update_traces(
                marker=dict(line=dict(width=0)),  # 默认无边框
            )
            
            # 找到选择年份的数据点
            selected_data = word_freq_data[word_freq_data["年份"] == selected_year]
            if not selected_data.empty:
                # 为选择的年份添加红色边框
                selected_idx = selected_data.index[0]
                fig.data[0].marker.line[selected_idx] = dict(width=3, color='red')
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("没有足够的数据生成词频趋势图")

# 数字化转型指数分布
elif chart_type == "数字化转型指数分布":
    st.write("### 数字化转型指数分布")
    
    if len(filtered_df) > 0:
        # 创建直方图
        fig = px.histogram(
            filtered_df,
            x="数字化转型指数",
            title="数字化转型指数分布",
            labels={"数字化转型指数": "数字化转型指数", "count": "企业数量"},
            color_discrete_sequence=["#3498db"],
            nbins=50
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("没有足够的数据生成分布图")

# 个股分析
if len(filtered_df) > 0:
    st.subheader("个股分析")
    
    # 获取筛选后数据中的股票列表
    stock_options = sorted(filtered_df["股票代码"].unique())
    
    if stock_options:
        selected_stock = st.selectbox(
            "选择股票代码",
            stock_options
        )
        
        if selected_stock:
            stock_data = filtered_df[filtered_df["股票代码"] == selected_stock]
            if not stock_data.empty:
                company_name = stock_data["企业名称"].iloc[0]
                st.write(f"### {company_name}（{selected_stock}）数字化转型分析")
                
                # 显示基本信息
                col1, col2 = st.columns(2)
                with col1:
                    st.write("**基本信息**")
                    st.write(f"企业名称：{company_name}")
                    
                    # 处理行业名称可能为空的情况
                    industry = stock_data['行业名称'].iloc[0]
                    st.write(f"行业：{industry if pd.notna(industry) else '无行业数据'}")
                    
                    st.write(f"数据年份范围：{stock_data['年份'].min()} - {stock_data['年份'].max()}")
                
                with col2:
                    st.write("**最新年度数据（数字化转型指数）**")
                    latest_data = stock_data[stock_data['年份'] == stock_data['年份'].max()]
                    st.metric("数字化转型指数", f"{latest_data['数字化转型指数'].iloc[0]:.2f}")
                    st.metric("技术维度", f"{latest_data['技术维度'].iloc[0]:.2f}")
                    st.metric("应用维度", f"{latest_data['应用维度'].iloc[0]:.2f}")
                
                # 显示个股趋势
                st.write("**年度趋势**")
                if len(stock_data) > 1:
                    fig = px.line(
                        stock_data,
                        x="年份",
                        y=["数字化转型指数", "技术维度", "应用维度"],
                        title=f"{company_name}数字化转型趋势",
                        labels={"value": "指数值", "variable": "指标类型"},
                        markers=True
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("只有一年数据，无法显示趋势图")

# 添加页脚
st.markdown("---")
st.markdown("© 2025 股票数字化转型指数分析仪表盘 | 基于Streamlit构建")
st.markdown("💡 提示：如果数据加载缓慢，请尝试减少筛选条件或显示行数")