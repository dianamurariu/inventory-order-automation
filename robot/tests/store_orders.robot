*** Settings ***
# Shared keywords and library setup
Resource    ../resources/store_keywords.resource
Suite Setup    Prepare Clean Store
Test Setup    Prepare Clean Store

*** Test Cases ***
Create And Confirm Valid Single Item Order From JSON
    # Smoke check for single-product order confirmation, total calculation, and stock deduction
    [Tags]    smoke    orders
    ${case}=    Get Order Case From Json    valid_orders    TC-01-single-item
    Create And Confirm Order    ${case}[order_id]    ${case}[items]
    Last Order Status Should Be    confirmed
    Last Order Total Should Be    ${case}[expected_total]
    Product Stock Should Be    PROD-001     ${case}[expected_remaining_stock][PROD-001]

Create And Confirm Valid Multi Item Order From JSON
    # Regression check for multi-item order confirmation and stock updates across SKUs
    [Tags]    regression    orders
    ${case}=    Get Order Case From Json    valid_orders    TC-02-multiple-items
    Create And Confirm Order    ${case}[order_id]    ${case}[items]
    Last Order Status Should Be     confirmed
    Last Order Total Should Be    ${case}[expected_total]
    Product Stock Should Be    PROD-001     ${case}[expected_remaining_stock][PROD-001]
    Product Stock Should Be    PROD-003     ${case}[expected_remaining_stock][PROD-003]

Cancel Confirmed Order Restore Product Stock
    # Verify cancelling a confirmed order updates status and restores reserved stock
    [Tags]    regression    orders
    ${items}=    Evaluate     [["PROD-003", 2]]
    Create and Confirm Order     ORD-RF-CANCEL-1    ${items}
    Cancel Order     ORD-RF-CANCEL-1
    Last Order Status Should Be     cancelled
    Product Stock Should Be    PROD-003     10

Invalid Order Raises Expected Exception From JSON
    # Data-driven negative tests for insufficient stock, unknown product, and empty orders
    [Tags]    negative    orders
    [Template]    Verify Invalid Order From JSON
    ERR-01-insufficient-stock    ValueError
    ERR-02-unknown-product    KeyError
    ERR-03-empty-order    ValueError


*** Keywords ***
Verify Invalid Order From JSON
    # Execute a single negative test case from JSON and assert expected exception type
    [Arguments]    ${test_id}    ${expected_exception}
    Prepare Clean Store 
    ${case}=    Get Order Case From Json    invalid_orders    ${test_id}
    Create And Confirm Order Expecting Error    ${case}[order_id]    ${case}[items]    ${expected_exception}