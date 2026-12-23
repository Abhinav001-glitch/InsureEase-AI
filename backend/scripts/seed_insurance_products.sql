
INSERT INTO insurance_products (
    insurer,
    product_name,
    product_variant,
    policy_uin
)
VALUES
(
    'care_health',
    'Care Supreme',
    'Not yet verified',
    'CHIHLIP27061V032627'
),
(
    'hdfc_ergo',
    'my: Optima Secure',
    'Not yet verified',
    'HDFHLIP26058V082526'
),
(
    'star_health',
    'Star Comprehensive Insurance Policy',
    'Not yet verified',
    'SHAHLIP26044V092526'
),
(
    'niva_bupa',
    'ReAssure 2.0',
    'Not yet verified',
    'NBHHLIP27054V032627'
)
ON CONFLICT (insurer, product_name, product_variant)
DO UPDATE SET
    policy_uin = EXCLUDED.policy_uin,
    updated_at = CURRENT_TIMESTAMP;
