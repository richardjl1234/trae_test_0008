import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application

def setup_chinese_font():
    chinese_font_paths = [
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
        '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
        '/usr/share/fonts/truetype/arphic/ukai.ttc',
        '/usr/share/fonts/truetype/arphic/uming.ttc',
    ]
    
    font_prop = None
    for font_path in chinese_font_paths:
        try:
            font_prop = fm.FontProperties(fname=font_path)
            plt.rcParams['font.family'] = font_prop.get_name()
            plt.rcParams['font.sans-serif'] = [font_prop.get_name()]
            break
        except:
            continue
    
    plt.rcParams['axes.unicode_minus'] = False
    return font_prop

font_prop = setup_chinese_font()

st.set_page_config(page_title="多项式曲线绘制器", layout="wide")

st.title("多项式曲线绘制器")
st.markdown("""
输入一个多项式方程，应用将自动绘制相应的曲线。
支持的格式：`y = x`, `y = x**2`, `y = 2*x**3 - 3*x**2 + x - 5` 等
""")

default_expr = "x**2"
expr_input = st.text_input("输入多项式表达式（只需要输入右侧部分，如 x**2）：", value=default_expr)

x_range = st.slider("选择 X 轴范围", min_value=-50, max_value=50, value=(-10, 10), step=1)

def safe_eval(expr_str, x_vals):
    try:
        x = sp.Symbol('x')
        transformations = standard_transformations + (implicit_multiplication_application,)
        expr = parse_expr(expr_str, transformations=transformations)
        f = sp.lambdify(x, expr, 'numpy')
        y_vals = f(x_vals)
        return y_vals, None
    except Exception as e:
        return None, str(e)

if st.button("绘制曲线"):
    if not expr_input.strip():
        st.error("请输入多项式表达式！")
    else:
        x_start, x_end = x_range
        x_vals = np.linspace(x_start, x_end, 1000)
        
        y_vals, error = safe_eval(expr_input, x_vals)
        
        if error:
            st.error(f"表达式解析错误: {error}")
            st.markdown("""
            **提示：**
            - 使用 `x**2` 表示 x²
            - 使用 `*` 表示乘法，如 `2*x` 而不是 `2x`
            - 支持的函数：`sin`, `cos`, `tan`, `exp`, `log`, `sqrt` 等
            """)
        else:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            valid_mask = np.isfinite(y_vals)
            if np.sum(valid_mask) > 0:
                y_valid = y_vals[valid_mask]
                y_min = np.min(y_valid)
                y_max = np.max(y_valid)
                
                y_margin = (y_max - y_min) * 0.1 if y_max != y_min else 1
                ax.set_ylim(y_min - y_margin, y_max + y_margin)
                
                ax.plot(x_vals, y_vals, linewidth=2, label=f'y = {expr_input}')
                ax.grid(True, alpha=0.3)
                ax.axhline(y=0, color='k', linewidth=0.5)
                ax.axvline(x=0, color='k', linewidth=0.5)
                ax.set_xlabel('x', fontsize=12, fontproperties=font_prop if font_prop else None)
                ax.set_ylabel('y', fontsize=12, fontproperties=font_prop if font_prop else None)
                ax.set_title(f'y = {expr_input} 的图像', fontsize=14, fontproperties=font_prop if font_prop else None)
                
                if font_prop:
                    legend = ax.legend(prop=font_prop)
                else:
                    ax.legend()
                
                st.pyplot(fig)
                
                st.subheader("函数信息")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("X 轴范围", f"[{x_start}, {x_end}]")
                with col2:
                    st.metric("Y 轴范围", f"[{y_min:.4f}, {y_max:.4f}]")
                with col3:
                    st.metric("采样点数", len(x_vals))
            else:
                st.error("在指定范围内没有有效的函数值！")

st.markdown("---")
st.subheader("示例表达式")
st.markdown("""
- 直线：`x` 或 `2*x + 1`
- 抛物线：`x**2` 或 `-x**2 + 3*x - 2`
- 三次曲线：`x**3 - 3*x**2 + 2`
- 三角函数：`sin(x)` 或 `cos(2*x)`
- 指数函数：`exp(x)` 或 `2**x`
- 组合函数：`x**2 * sin(x)` 或 `x**3 - 3*x + 2`
""")
