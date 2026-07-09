import pandas as pd
import streamlit as st

# Cấu hình trang web (Tên hiển thị trên tab trình duyệt)
st.set_page_config(
    page_title="Hệ Thống Tính Tiền 10 Phòng Trọ",
    page_icon="🏠",
    layout="wide",  # Chuyển sang giao diện rộng để dễ nhìn bảng số liệu
)

# Tiêu đề ứng dụng
st.title("🏠 Hệ Thống Tính Tiền Phòng Trọ Tự Động (Quản Lý 10 Phòng)")
st.write(
    "Ứng dụng hỗ trợ chủ trọ quản lý, nhập liệu tập trung và xuất hóa đơn nhanh chóng cho từng phòng."
)

st.divider()

# --- PHẦN 1: CÀI ĐẶT ĐỊNH MỨC GIÁ (Thanh bên trái - Sidebar) ---
st.sidebar.header("⚙️ Cấu Hình Bảng Giá Chung")
gia_phong = st.sidebar.number_input(
    "Tiền phòng cố định (VNĐ):", min_value=0, value=2500000, step=100000
)
gia_dien = st.sidebar.number_input(
    "Giá điện (VNĐ/kWh):", min_value=0, value=3500, step=100
)
gia_nuoc = st.sidebar.number_input(
    "Giá nước (VNĐ/khối):", min_value=0, value=15000, step=500
)
gia_wifi = st.sidebar.number_input(
    "Tiền Wifi/Phòng (VNĐ):", min_value=0, value=100000, step=10000
)
gia_rac = st.sidebar.number_input(
    "Tiền rác & dịch vụ (VNĐ):", min_value=0, value=50000, step=5000
)

# --- PHẦN 2: QUẢN LÝ VÀ NHẬP SỐ LIỆU TẬP TRUNG (10 PHÒNG) ---
st.header("📝 Bảng Nhập Chỉ Số Tiêu Thụ (10 Phòng)")
st.caption(
    "Mẹo: Bạn có thể click trực tiếp vào ô để sửa số điện/nước cũ và mới của từng phòng."
)

# Khởi tạo dữ liệu mặc định ban đầu cho 10 phòng bằng DataFrame
if "df_phong" not in st.session_state:
    data = {
        "Phòng": [f"Phòng {i}" for i in range(101, 111)],  # Từ Phòng 101 đến 110
        "Số người": [3] * 10,
        "Điện Cũ (kWh)": [1200] * 10,
        "Điện Mới (kWh)": [1350] * 10,
        "Nước Cũ (khối)": [450] * 10,
        "Nước Mới (khối)": [462] * 10,
    }
    st.session_state.df_phong = pd.DataFrame(data)

# Sử dụng st.data_editor chuẩn Streamlit để chủ trọ nhập liệu cực nhanh trên giao diện bảng
edited_df = st.data_editor(
    st.session_state.df_phong,
    column_config={
        "Phòng": st.column_config.TextColumn("Tên Phòng", disabled=True),
        "Số người": st.column_config.NumberColumn(
            "Số người", min_value=1, max_value=10, step=1
        ),
        "Điện Cũ (kWh)": st.column_config.NumberColumn(
            "Số Điện Cũ", min_value=0
        ),
        "Điện Mới (kWh)": st.column_config.NumberColumn(
            "Số Điện Mới", min_value=0
        ),
        "Nước Cũ (khối)": st.column_config.NumberColumn(
            "Số Nước Cũ", min_value=0
        ),
        "Nước Mới (khối)": st.column_config.NumberColumn(
            "Số Nước Mới", min_value=0
        ),
    },
    disabled=["Phòng"],
    hide_index=True,
    use_container_width=True,
)

# Cập nhật lại dữ liệu vào session_state sau khi sửa
st.session_state.df_phong = edited_df

# --- PHẦN 3: TÍNH TOÁN LOGIC CHO TẤT CẢ CÁC PHÒNG ---
# Tạo các bản sao dữ liệu để tính toán lượng tiêu thụ và thành tiền
df_calc = edited_df.copy()
df_calc["Điện tiêu thụ"] = (
    df_calc["Điện Mới (kWh)"] - df_calc["Điện Cũ (kWh)"]
)
df_calc["Nước tiêu thụ"] = (
    df_calc["Nước Mới (khối)"] - df_calc["Nước Cũ (khối)"]
)

# Kiểm tra lỗi nhập liệu (Số mới < Số cũ)
loi_nhap_lieu = (df_calc["Điện tiêu thụ"] < 0) | (df_calc["Nước tiêu thụ"] < 0)

if loi_nhap_lieu.any():
    phong_loi = df_calc[loi_nhap_lieu]["Phòng"].tolist()
    st.error(
        f"❌ Lỗi: Có phòng có số mới nhỏ hơn số cũ ({', '.join(phong_loi)}). Vui lòng kiểm tra lại bảng nhập liệu!"
    )
else:
    # Tính tiền chi tiết từng phòng
    df_calc["Tiền Phòng"] = gia_phong
    df_calc["Tiền Điện"] = df_calc["Điện tiêu thụ"] * gia_dien
    df_calc["Tiền Nước"] = df_calc["Nước tiêu thụ"] * gia_nuoc
    df_calc["Tiền Wifi"] = gia_wifi
    df_calc["Tiền Rác"] = gia_rac
    df_calc["Tổng Tiền"] = (
        df_calc["Tiền Phòng"]
        + df_calc["Tiền Điện"]
        + df_calc["Tiền Nước"]
        + df_calc["Tiền Wifi"]
        + df_calc["Tiền Rác"]
    )
    df_calc["Mỗi Người Đóng"] = df_calc["Tổng Tiền"] / df_calc["Số người"]

    st.divider()

    # --- PHẦN 4: HIỂN THỊ HÓA ĐƠN CHI TIẾT THEO TỪNG PHÒNG ---
    st.header("📊 Tra Cứu & Xuất Hóa Đơn Chi Tiết")

    # Cho phép chọn phòng cần xem hóa đơn và xuất text gửi Zalo
    phong_selected = st.selectbox(
        "Chọn phòng để xem chi tiết hóa đơn:", df_calc["Phòng"].tolist()
    )

    # Lấy dữ liệu của phòng được chọn
    r = df_calc[df_calc["Phòng"] == phong_selected].iloc[0]

    # Hiển thị tổng tiền của phòng đó bằng st.metric
    st.metric(
        label=f"💰 TỔNG SỐ TIỀN {phong_selected.upper()} CẦN THANH TOÁN",
        value=f"{r['Tổng Tiền']:,.0f} VNĐ",
    )

    # Tạo layout 2 cột: Cột 1 hiện bảng Markdown, Cột 2 hiện Tin nhắn copy gửi Zalo
    col_bill, col_sms = st.columns([3, 2])

    with col_bill:
        st.markdown(f"**Chi tiết cấu thành tiền {phong_selected}:**")
        st.markdown(f"""
        | Khoản mục | Chi tiết chỉ số | Thành tiền (VNĐ) |
        | :--- | :--- | :--- |
        | **🏠 Tiền phòng cố định** | Diện tích tiêu chuẩn | {r['Tiền Phòng']:,.0f} |
        | **⚡ Tiền điện** | {r['Điện tiêu thụ']} kWh x {gia_dien:,.0f}đ | {r['Tiền Điện']:,.0f} |
        | **💧 Tiền nước** | {r['Nước tiêu thụ']} khối x {gia_nuoc:,.0f}đ | {r['Tiền Nước']:,.0f} |
        | **🌐 Tiền Wifi** | Gói cố định / phòng | {r['Tiền Wifi']:,.0f} |
        | **🗑️ Tiền rác & dịch vụ** | Gói cố định / phòng | {r['Tiền Rác']:,.0f} |
        """)
        st.info(
            f"👥 Phòng có **{int(r['Số người'])} người** ➜ Mỗi người cần đóng: **{r['Mỗi Người Đóng']:,.0f} VNĐ**"
        )

    with col_sms:
        st.markdown("**📱 Tin nhắn gửi nhanh qua Zalo:**")
        tin_nhan = (
            f"Thông báo tiền phòng tháng này ({phong_selected}):\n"
            f"- Tiền phòng: {r['Tiền Phòng']:,.0f}đ\n"
            f"- Điện: {r['Điện tiêu thụ']}kWh ({r['Tiền Điện']:,.0f}đ)\n"
            f"- Nước: {r['Nước tiêu thụ']} khối ({r['Tiền Nước']:,.0f}đ)\n"
            f"- Wifi + Rác: {(r['Tiền Wifi']+r['Tiền Rác']):,.0f}đ\n"
            f"👉 TỔNG: {r['Tổng Tiền']:,.0f}đ\n"
            f"👉 Mỗi người: {r['Mỗi Người Đóng']:,.0f}đ.\n"
            f"Các bạn phòng {phong_selected.split()[-1]} chuyển khoản sớm nhé!"
        )
        st.text_area(
            f"Nhấp đúp chuột vào khung dưới để copy tin nhắn {phong_selected}:",
            value=tin_nhan,
            height=180,
        )

    # --- TÍNH NĂNG THÊM: XEM BẢNG TỔNG HỢP 10 PHÒNG ---
    st.divider()
    with st.expander("📈 Xem bảng tổng hợp doanh thu tất cả các phòng"):
        # Định dạng lại tiền tệ để hiển thị bảng tổng hợp đẹp mắt hơn
        df_display = df_calc[
            [
                "Phòng",
                "Số người",
                "Điện tiêu thụ",
                "Nước tiêu thụ",
                "Tổng Tiền",
                "Mỗi Người Đóng",
            ]
        ].copy()
        df_display["Tổng Tiền"] = df_display["Tổng Tiền"].apply(
            lambda x: f"{x:,.0f} đ"
        )
        df_display["Mỗi Người Đóng"] = df_display["Mỗi Người Đóng"].apply(
            lambda x: f"{x:,.0f} đ"
        )
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        st.success(
            f"🎉 Tổng doanh thu dự kiến từ 10 phòng: **{df_calc['Tổng Tiền'].sum():,.0f} VNĐ**"
        )
