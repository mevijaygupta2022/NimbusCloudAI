"""CPQ Storefront view."""
import requests
import streamlit as st

from utils import get_api_url, get_secure_headers, load_products


def render():
    st.title("Configure, Price, Quote (CPQ)")
    st.write("Select your product family below to configure licenses.")

    products = load_products()
    if not products:
        st.error("⚠️ Cannot connect to the product catalog.")
        return

    product_families = {}
    for p in products:
        family_name = p["name"].split(" - ")[0].replace("Nimbus ", "")
        if family_name not in product_families:
            product_families[family_name] = []
        product_families[family_name].append(p)

    if "cart" not in st.session_state:
        st.session_state.cart = {}

    col_main, col_quote = st.columns([3, 1.2])

    with col_main:
        tab_names = list(product_families.keys())
        tabs = st.tabs(tab_names[:4])

        for i, tab in enumerate(tabs):
            family = tab_names[i]
            family_products = product_families[family]

            with tab:
                st.subheader(f"{family} Suites")
                grid_cols = st.columns(len(family_products))

                for j, p in enumerate(family_products):
                    with grid_cols[j]:
                        tier_name = (
                            p["name"].split(" - ")[1].replace(" Edition", "")
                        )
                        is_highlighted = "Enterprise" in tier_name
                        card_class = (
                            "pricing-card-highlight"
                            if is_highlighted
                            else "pricing-card"
                        )
                        badge_html = (
                            "<div class='badge'>Most Popular</div>"
                            if is_highlighted
                            else ""
                        )
                        card_html = f"""
<div class="{card_class}">
{badge_html}
<h4 style="color: #42526e; margin-top:10px;">{tier_name}</h4>
<div class="price-text">${p['price']:,.0f}</div>
<div class="price-subtext">per user / month</div>
<div class="desc-text">{p['description']}</div>
</div>
"""
                        st.markdown(card_html, unsafe_allow_html=True)

                        current_qty = st.session_state.cart.get(
                            p["id"], {"qty": 0, "name": p["name"]}
                        )["qty"]
                        new_qty = st.number_input(
                            "Licenses",
                            min_value=0,
                            max_value=1000,
                            value=current_qty,
                            key=f"qty_{p['id']}",
                            label_visibility="collapsed",
                        )

                        if new_qty > 0:
                            st.session_state.cart[p["id"]] = {
                                "qty": new_qty,
                                "name": p["name"],
                            }
                        elif new_qty == 0 and p["id"] in st.session_state.cart:
                            del st.session_state.cart[p["id"]]

    with col_quote:
        st.markdown('<div class="quote-box">', unsafe_allow_html=True)
        st.subheader("📑 Live Quote")

        if not st.session_state.cart:
            st.info("Select products from the catalog to build your quote.")
        else:
            cart_payload = [
                {"product_id": pid, "quantity": data["qty"]}
                for pid, data in st.session_state.cart.items()
            ]
            res = requests.post(
                f"{get_api_url()}/quotes/simulate",
                json={"items": cart_payload},
                headers=get_secure_headers(),
                timeout=10,
            )

            if res.status_code == 200:
                quote = res.json()
                st.write("**Selected Licenses:**")
                for item in quote["line_items"]:
                    short_name = (
                        item["product_name"]
                        .replace("Nimbus ", "")
                        .replace(" Edition", "")
                    )
                    st.write(f"{item['quantity']}x {short_name}")

                st.divider()
                st.write(f"Subtotal: **${quote['subtotal']:,.2f}**")

                if quote["discount_amount"] > 0:
                    st.success(f"🏷️ {quote['discount_reason']}")
                    st.write(
                        f"Discount: **-${quote['discount_amount']:,.2f}**"
                    )

                st.metric(
                    "Total ARR", f"${quote['final_total']:,.2f}"
                )
                st.divider()
                st.button("✅ Sign Contract", type="primary", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
