from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Tra cứu tồn kho", layout="wide")

DATA_FILE = Path(__file__).with_name("tonkho.csv")
EXPECTED_COLUMNS = [
    "Material",
    "Material Description",
    "BUN",
    "Unrestricted-Use",
]


@st.cache_data
def load_data():
    if not DATA_FILE.exists():
        return pd.DataFrame(columns=EXPECTED_COLUMNS)

    data = pd.read_csv(
        DATA_FILE,
        encoding="latin1",
        dtype=str,
        keep_default_na=False,
    )
    return data.reindex(columns=EXPECTED_COLUMNS, fill_value="")


def save_data(dataframe: pd.DataFrame) -> None:
    dataframe = dataframe.reindex(columns=EXPECTED_COLUMNS).fillna("")
    dataframe.to_csv(DATA_FILE, index=False, encoding="latin1")
    load_data.clear()


def normalize_text(value: str) -> str:
    return str(value).strip()


def row_label(dataframe: pd.DataFrame, index: int) -> str:
    row = dataframe.loc[index]
    material = row.get("Material", "")
    description = row.get("Material Description", "")
    return f"{index + 1}. {material} - {description}"


if "inventory_df" not in st.session_state:
    st.session_state.inventory_df = load_data()

st.title("📦 TRA CỨU TỒN KHO")

tab_search, tab_manage = st.tabs(["Tra cứu", "Thêm / Sửa / Xóa"])

with tab_search:
    keyword = st.text_input("Nhập mã vật tư hoặc tên vật tư")
    current_df = st.session_state.inventory_df

    if keyword:
        result = current_df[
            current_df.astype(str)
            .apply(
                lambda column: column.str.contains(
                    keyword,
                    case=False,
                    na=False,
                )
            )
            .any(axis=1)
        ]
    else:
        result = current_df

    st.write(f"Tìm thấy {len(result)} kết quả")
    st.dataframe(result, use_container_width=True, height=600)

with tab_manage:
    current_df = st.session_state.inventory_df.copy()

    col_add, col_edit, col_delete = st.columns(3)

    with col_add:
        st.subheader("Thêm vật tư")
        with st.form("add_material_form", clear_on_submit=True):
            add_material = st.text_input("Material")
            add_description = st.text_input("Material Description")
            add_bun = st.text_input("BUN")
            add_stock = st.text_input("Unrestricted-Use")
            add_submitted = st.form_submit_button("Thêm")

        if add_submitted:
            new_row = pd.DataFrame(
                [
                    {
                        "Material": normalize_text(add_material),
                        "Material Description": normalize_text(add_description),
                        "BUN": normalize_text(add_bun),
                        "Unrestricted-Use": normalize_text(add_stock),
                    }
                ]
            )
            updated_df = pd.concat([current_df, new_row], ignore_index=True)
            st.session_state.inventory_df = updated_df
            save_data(updated_df)
            st.success("Đã thêm vật tư mới.")
            st.rerun()

    with col_edit:
        st.subheader("Sửa vật tư")
        if current_df.empty:
            st.info("Chưa có dữ liệu để sửa.")
        else:
            edit_index = st.selectbox(
                "Chọn dòng cần sửa",
                options=list(current_df.index),
                format_func=lambda idx: row_label(current_df, idx),
                key="edit_row_select",
            )
            selected_row = current_df.loc[edit_index]

            with st.form("edit_material_form"):
                edit_material = st.text_input("Material", value=selected_row["Material"])
                edit_description = st.text_input(
                    "Material Description",
                    value=selected_row["Material Description"],
                )
                edit_bun = st.text_input("BUN", value=selected_row["BUN"])
                edit_stock = st.text_input(
                    "Unrestricted-Use",
                    value=selected_row["Unrestricted-Use"],
                )
                edit_submitted = st.form_submit_button("Lưu chỉnh sửa")

            if edit_submitted:
                updated_df = current_df.copy()
                updated_df.loc[edit_index] = [
                    normalize_text(edit_material),
                    normalize_text(edit_description),
                    normalize_text(edit_bun),
                    normalize_text(edit_stock),
                ]
                st.session_state.inventory_df = updated_df
                save_data(updated_df)
                st.success("Đã cập nhật vật tư.")
                st.rerun()

    with col_delete:
        st.subheader("Xóa vật tư")
        if current_df.empty:
            st.info("Chưa có dữ liệu để xóa.")
        else:
            delete_index = st.selectbox(
                "Chọn dòng cần xóa",
                options=list(current_df.index),
                format_func=lambda idx: row_label(current_df, idx),
                key="delete_row_select",
            )

            st.warning("Hành động này sẽ xóa dòng đã chọn khỏi file CSV.")
            if st.button("Xóa vật tư", type="secondary"):
                updated_df = current_df.drop(index=delete_index).reset_index(drop=True)
                st.session_state.inventory_df = updated_df
                save_data(updated_df)
                st.success("Đã xóa vật tư.")
                st.rerun()

    st.divider()
    st.subheader("Dữ liệu hiện tại")
    st.dataframe(st.session_state.inventory_df, use_container_width=True, height=500)