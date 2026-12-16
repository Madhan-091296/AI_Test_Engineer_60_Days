# Traceability matrix

Every requirement and the automated tests that prove it. Tests live in `shopeasy-playwright-framework/tests/`. "Bug" shows which deliberate bug of bugs mode the tests catch ([bugs-mode.md](bugs-mode.md)).

| Requirement | API tests | UI and end-to-end tests | Bug |
| --- | --- | --- | --- |
| REQ-AUTH-01 Register | `test_register_then_login_returns_a_token`, `test_email_must_be_unique`, `test_weak_passwords_are_rejected` | `test_new_customer_can_register_and_log_in`, `test_registration_errors`, `test_email_already_registered` | |
| REQ-AUTH-02 Log in | `test_wrong_password_is_rejected`, `test_me_returns_the_logged_in_user` | `test_customer_logs_in`, `test_login_errors`, `test_login_returns_to_the_page_you_wanted` | |
| REQ-AUTH-03 Lockout | `test_locked_account_cannot_log_in`, `test_five_wrong_passwords_lock_the_account` | `test_login_errors[locked_account]` | |
| REQ-AUTH-04 Log out | `test_logout_ends_the_session`, `test_protected_endpoint_needs_a_token` | `test_logout` | |
| REQ-CAT-01 Pages | `test_first_page_has_eight_products`, `test_pages_do_not_overlap`, `test_invalid_list_parameters` | `test_first_page_shows_eight_products`, `test_next_page` | |
| REQ-CAT-02 Search | `test_search_ignores_upper_and_lower_case` | `test_search_finds_matching_products`, `test_search_with_no_results_shows_an_empty_state`, `test_search_is_kept_in_the_address` | 3 |
| REQ-CAT-03 Filter | `test_category_filter` | `test_filter_by_category` | |
| REQ-CAT-04 Sort | `test_sort_by_price` | `test_sort_by_price` (UI) | |
| REQ-CAT-05 Stock | `test_out_of_stock_product_cannot_be_added` | `test_out_of_stock_cannot_be_added`, `test_low_stock_label` | |
| REQ-CAT-06 Loading and errors | | `test_loading_message_while_products_load`, `test_server_error_shows_a_message_and_retry_works`, `test_page_shows_what_the_api_returns` | |
| REQ-CAT-07 Details | `test_unknown_product_returns_404` | `test_product_details` | |
| REQ-REV-01 Reviews | `test_customer_can_review_once`, `test_review_validation` | `test_write_a_review`, `test_review_needs_a_rating`, `test_visitors_must_log_in_to_review` | |
| REQ-CART-01 Add | `test_adding_the_same_product_twice_adds_up`, `test_quantity_must_be_1_to_10`, `test_cannot_add_more_than_stock` | `test_add_from_the_list_updates_the_badge`, `test_add_two_to_the_cart`, `test_cannot_add_more_than_stock` (UI) | 5 |
| REQ-CART-02 Change and remove | `test_remove_item` | `test_change_quantity`, `test_remove_after_confirming`, `test_cancel_in_the_dialog_keeps_the_item`, `test_removing_everything_shows_the_empty_cart` | 7 |
| REQ-CART-03 FIRST10 | `test_first10_is_10_percent_up_to_200`, `test_first10_only_for_the_first_order`, `test_unknown_coupon` | `test_first10_coupon`, `test_unknown_coupon_message`, `test_first_purchase_with_coupon_and_express_delivery` | 1 |
| REQ-CART-04 Delivery | `test_express_delivery_costs_149` | `test_express_delivery`, `test_totals_add_up`, `test_cart_shows_lines_and_totals` | |
| REQ-CHK-01 Address | `test_address_validation` | `test_field_errors_are_shown_next_to_the_field` | |
| REQ-CHK-02 Payment | `test_payment_validation`, `test_other_payment_methods`, `test_cash_on_delivery_only_under_5000` | `test_pay_by_card`, `test_invalid_card_number`, `test_cash_on_delivery_refused_from_5000`, `test_only_the_chosen_payment_fields_are_shown` | 2 |
| REQ-CHK-03 Place order | `test_place_order_with_upi`, `test_empty_cart_cannot_be_ordered` | `test_place_order_with_upi` (UI), `test_button_is_disabled_while_the_order_is_placed`, `test_api_setup_then_ui_checkout` | |
| REQ-ORD-01 History | | `test_order_appears_in_my_orders`, `test_new_customer_has_no_orders`, `test_download_orders_as_csv` | |
| REQ-ORD-02 Cancel | `test_cancel_gives_the_stock_back`, `test_shipped_order_cannot_be_cancelled` | `test_cancel_an_order`, `test_cancel_and_stock_comes_back` | 4 |
| REQ-ORD-03 Return | `test_return_window_is_14_days`, `test_final_sale_items_cannot_be_returned` | `test_return_a_delivered_order`, `test_no_return_button_after_14_days` | |
| REQ-ORD-04 Privacy | `test_customers_cannot_see_each_others_orders` | `test_another_customers_order_page_is_not_found` | |
| REQ-ADMIN-01 Products | `test_admin_can_create_a_product`, `test_customers_cannot_change_products`, `test_product_validation`, `test_patch_changes_only_the_given_field`, `test_deleted_product_is_gone` | `test_admin_adds_a_product_that_customers_can_find`, `test_admin_sees_validation_errors`, `test_admin_deletes_a_product`, `test_customers_cannot_open_the_admin_page` | 6 |
| REQ-ADMIN-02 Order status | `test_admin_status_flow` | `test_admin_ships_an_order_and_the_customer_sees_it` | |
| REQ-PROF-01 Photo | | `test_upload_a_photo`, `test_upload_rules` | |
| REQ-HELP-01 Help | | `test_help_assistant_in_the_iframe`, `test_faq_opens`, `test_terms_open_in_a_new_tab` | |
| REQ-NFR-01 Accessibility | | `tests/a11y/test_accessibility.py` (scans, keyboard, ARIA snapshot) | |
| REQ-NFR-02 Security | `security` marker tests | `test_product_name_with_html_is_shown_as_text`, access tests | |
| REQ-NFR-03 Responsive | | `test_phone_layout_has_a_menu_button` | |
| REQ-NFR-04 API | `tests/api/test_contract.py` | | |

Regenerate the list of tests for a requirement area at any time: `pytest --collect-only -q -k "cart"`.
