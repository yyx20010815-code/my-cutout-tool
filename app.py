import streamlit as st
from rembg import remove
from PIL import Image
import io

# 设置网页标题和布局
st.set_page_config(page_title="电商图自动生成器", page_icon="🛍️")

st.title("🛍️ 产品AI抠图 & 800x800白底生成器")
st.markdown("---")

# 侧边栏说明
st.sidebar.info("💡 这是一个本地运行的 Python Web 应用。使用 rembg 算法进行抠图，稳定性远高于纯浏览器插件。")

def process_image(input_image):
    """
    核心处理逻辑：
    1. AI 抠图 (移除背景)
    2. 创建 800x800 白色画布
    3. 将产品按比例缩放并居中放置
    """
    # 1. 移除背景
    # 第一次运行时，这里会自动下载 U2NET 模型，可能需要一点时间
    no_bg_image = remove(input_image)

    # 2. 准备画布 (800x800 白色)
    target_size = (800, 800)
    final_image = Image.new("RGB", target_size, (255, 255, 255))

    # 3. 计算缩放比例 (保持长宽比，留出一点边距)
    # 假设我们希望产品最大占 700x700，留 50px 边距，这样更好看
    max_content_size = 700 
    
    # 获取原始宽高
    orig_w, orig_h = no_bg_image.size
    
    # 计算缩放比
    ratio = min(max_content_size / orig_w, max_content_size / orig_h)
    new_w = int(orig_w * ratio)
    new_h = int(orig_h * ratio)
    
    # 缩放产品图 (使用高质量重采样)
    resized_product = no_bg_image.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # 4. 计算居中位置
    offset_x = (target_size[0] - new_w) // 2
    offset_y = (target_size[1] - new_h) // 2
    
    # 5. 合成 (使用 alpha 通道作为掩码)
    final_image.paste(resized_product, (offset_x, offset_y), mask=resized_product)
    
    return final_image

# --- 界面主体 ---

uploaded_file = st.file_uploader("请上传产品图片 (JPG/PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # 显示原图
    image = Image.open(uploaded_file)
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📸 原图")
        st.image(image, use_container_width=True)

    with col2:
        st.subheader("✨ 处理结果 (800x800)")
        
        # 添加一个处理按钮，避免重复计算
        if st.button("开始生成白底图", type="primary"):
            with st.spinner("正在进行AI抠图与合成，请稍候..."):
                try:
                    # 调用处理函数
                    result_img = process_image(image)
                    
                    # 显示结果
                    st.image(result_img, caption="最终效果预览", use_container_width=True)
                    
                    # 转换图片为字节流供下载
                    buf = io.BytesIO()
                    result_img.save(buf, format="JPEG", quality=95)
                    byte_im = buf.getvalue()
                    
                    # 下载按钮
                    st.download_button(
                        label="📥 下载最终图片",
                        data=byte_im,
                        file_name="product_800x800.jpg",
                        mime="image/jpeg"
                    )
                    st.success("处理完成！")
                    
                except Exception as e:
                    st.error(f"发生错误: {str(e)}")
                    st.info("如果是第一次运行，可能是模型下载超时。请确保网络通畅再试一次。")

else:
    st.info("请先在上方上传一张图片。")