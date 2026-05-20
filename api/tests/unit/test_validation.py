"""Unit tests for input validation on order endpoints.

Validates:
- Requirement 7.1: Empty items list rejection
- Requirement 7.2: Missing product field rejection
- Requirement 7.3: Missing variation field rejection
- Requirement 7.4: Invalid UUID format rejection (GET and PATCH)
- Requirement 7.5: Missing required fields identified
"""

import pytest


@pytest.mark.asyncio
async def test_empty_items_list_rejected(test_client, auth_headers_customer):
    """Requirement 7.1: POST /orders with empty items list returns 400."""
    response = await test_client.post(
        "/orders", json={"items": []}, headers=auth_headers_customer
    )
    assert response.status_code == 400
    data = response.json()
    assert "error" in data


@pytest.mark.asyncio
async def test_missing_product_field_rejected(test_client, auth_headers_customer):
    """Requirement 7.2: POST /orders with item missing 'product' field returns 400."""
    response = await test_client.post(
        "/orders",
        json={"items": [{"variation": "Vanilla"}]},
        headers=auth_headers_customer,
    )
    assert response.status_code == 400
    data = response.json()
    assert "error" in data


@pytest.mark.asyncio
async def test_missing_variation_field_rejected(test_client, auth_headers_customer):
    """Requirement 7.3: POST /orders with item missing 'variation' field returns 400."""
    response = await test_client.post(
        "/orders",
        json={"items": [{"product": "Latte"}]},
        headers=auth_headers_customer,
    )
    assert response.status_code == 400
    data = response.json()
    assert "error" in data


@pytest.mark.asyncio
async def test_get_order_invalid_uuid_rejected(test_client, auth_headers_customer):
    """Requirement 7.4: GET /orders/{id} with invalid UUID format returns 400."""
    response = await test_client.get(
        "/orders/not-a-valid-uuid", headers=auth_headers_customer
    )
    assert response.status_code == 400
    data = response.json()
    assert "error" in data


@pytest.mark.asyncio
async def test_patch_order_status_invalid_uuid_rejected(
    test_client, auth_headers_manager
):
    """Requirement 7.4: PATCH /orders/{id}/status with invalid UUID format returns 400."""
    response = await test_client.patch(
        "/orders/not-a-valid-uuid/status", headers=auth_headers_manager
    )
    assert response.status_code == 400
    data = response.json()
    assert "error" in data
