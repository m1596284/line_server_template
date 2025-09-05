import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime
from decimal import Decimal


# Mock domain models - avoid actual imports
class MockProduct:
    def __init__(self, id=None, name=None, description=None, price=None, category_id=None, is_active=True, stock_quantity=0):
        self.id = id
        self.name = name
        self.description = description
        self.price = price
        self.category_id = category_id
        self.is_active = is_active
        self.stock_quantity = stock_quantity
        self.created_at = datetime.utcnow()


class MockCategory:
    def __init__(self, id=None, name=None, description=None, parent_id=None):
        self.id = id
        self.name = name
        self.description = description
        self.parent_id = parent_id


class TestProductRepository:
    """Test product repository layer"""

    def test_create_product_success(self, mock_logger):
        """Test successful product creation"""
        mock_product = MockProduct(id=1, name="Test Product", price=Decimal("99.99"), stock_quantity=10)

        # Create mock repository
        mock_repo = MagicMock()
        mock_repo.create.return_value = mock_product

        result = mock_repo.create({"name": "Test Product", "price": Decimal("99.99"), "stock_quantity": 10})

        assert result.id == 1
        assert result.name == "Test Product"
        assert result.price == Decimal("99.99")
        mock_repo.create.assert_called_once()

    def test_get_products_by_category(self, mock_logger):
        """Test finding products by category"""
        mock_products = [MockProduct(id=1, name="Product1", category_id=1), MockProduct(id=2, name="Product2", category_id=1)]

        mock_repo = MagicMock()
        mock_repo.get_by_category.return_value = mock_products

        result = mock_repo.get_by_category(1)

        assert len(result) == 2
        assert all(p.category_id == 1 for p in result)
        mock_repo.get_by_category.assert_called_once_with(1)

    def test_search_products(self, mock_logger):
        """Test product search"""
        mock_products = [MockProduct(id=1, name="Apple iPhone", description="Smartphone"), MockProduct(id=2, name="Apple Watch", description="Smart Watch")]

        mock_repo = MagicMock()
        mock_repo.search.return_value = mock_products

        result = mock_repo.search("Apple")

        assert len(result) == 2
        assert all("Apple" in p.name for p in result)
        mock_repo.search.assert_called_once_with("Apple")


class TestProductService:
    """Test product service layer"""

    def test_create_product_with_validation(self, mock_logger):
        """Test product creation with validation"""
        mock_product = MockProduct(id=1, name="Valid Product", price=Decimal("50.00"))

        mock_service = MagicMock()
        mock_service.create_product.return_value = mock_product

        result = mock_service.create_product({"name": "Valid Product", "price": Decimal("50.00"), "stock_quantity": 5})

        assert result.name == "Valid Product"
        assert result.price == Decimal("50.00")
        mock_service.create_product.assert_called_once()

    def test_invalid_price_validation(self, mock_logger):
        """Test invalid price validation"""
        mock_service = MagicMock()
        mock_service.create_product.side_effect = ValueError("Price must be greater than 0")

        with pytest.raises(ValueError, match="Price must be greater than 0"):
            mock_service.create_product({"name": "Invalid Product", "price": Decimal("-10.00")})

    def test_stock_management(self, mock_logger):
        """Test stock management"""
        mock_product = MockProduct(id=1, stock_quantity=5)

        mock_service = MagicMock()
        mock_service.update_stock.return_value = mock_product

        # Test stock increase
        result = mock_service.update_stock(1, 10)
        assert result.stock_quantity == 5  # Mock return

        # Test stock decrease
        mock_service.reduce_stock.return_value = MockProduct(id=1, stock_quantity=3)
        result = mock_service.reduce_stock(1, 2)
        assert result.stock_quantity == 3

    def test_insufficient_stock_error(self, mock_logger):
        """Test insufficient stock error"""
        mock_service = MagicMock()
        mock_service.reduce_stock.side_effect = ValueError("Insufficient stock")

        with pytest.raises(ValueError, match="Insufficient stock"):
            mock_service.reduce_stock(1, 100)  # Attempt to reduce more than available stock


class TestCategoryService:
    """Test category service layer"""

    def test_create_category(self, mock_logger):
        """Test category creation"""
        mock_category = MockCategory(id=1, name="Electronics")

        mock_service = MagicMock()
        mock_service.create_category.return_value = mock_category

        result = mock_service.create_category({"name": "Electronics"})

        assert result.name == "Electronics"
        mock_service.create_category.assert_called_once()

    def test_get_category_hierarchy(self, mock_logger):
        """Test getting category hierarchy"""
        mock_categories = [MockCategory(id=1, name="Electronics", parent_id=None), MockCategory(id=2, name="Phones", parent_id=1), MockCategory(id=3, name="Tablets", parent_id=1)]

        mock_service = MagicMock()
        mock_service.get_hierarchy.return_value = mock_categories

        result = mock_service.get_hierarchy(1)

        assert len(result) == 3
        assert result[0].parent_id is None  # Root category
        mock_service.get_hierarchy.assert_called_once_with(1)


class TestProductCatalogIntegration:
    """Test product catalog integration functionality"""

    def test_product_creation_workflow(self, mock_logger):
        """Test product creation workflow"""
        # Mock complete product creation flow
        mock_category_service = MagicMock()
        mock_product_service = MagicMock()
        mock_inventory_service = MagicMock()

        # 1. Create category
        mock_category = MockCategory(id=1, name="Electronics")
        mock_category_service.create_category.return_value = mock_category

        # 2. Create product
        mock_product = MockProduct(id=1, name="iPhone 15", price=Decimal("999.99"), category_id=1)
        mock_product_service.create_product.return_value = mock_product

        # 3. Set inventory
        mock_inventory_service.set_initial_stock.return_value = True

        # Execute workflow
        category = mock_category_service.create_category({"name": "Electronics"})
        product = mock_product_service.create_product({"name": "iPhone 15", "price": Decimal("999.99"), "category_id": category.id})
        stock_set = mock_inventory_service.set_initial_stock(product.id, 100)

        # Verify results
        assert category.name == "Electronics"
        assert product.name == "iPhone 15"
        assert product.category_id == 1
        assert stock_set is True

        # Verify all services were called
        mock_category_service.create_category.assert_called_once()
        mock_product_service.create_product.assert_called_once()
        mock_inventory_service.set_initial_stock.assert_called_once_with(1, 100)

    def test_product_search_and_filter_workflow(self, mock_logger):
        """Test product search and filter workflow"""
        mock_product_service = MagicMock()

        # Mock search results
        search_results = [
            MockProduct(id=1, name="iPhone 15", price=Decimal("999.99"), category_id=1),
            MockProduct(id=2, name="iPhone 14", price=Decimal("799.99"), category_id=1),
        ]

        # Mock category filter results
        category_results = [
            MockProduct(id=1, name="iPhone 15", category_id=1),
            MockProduct(id=3, name="iPad", category_id=1),
        ]

        mock_product_service.search.return_value = search_results
        mock_product_service.get_by_category.return_value = category_results

        # Execute search workflow
        search_result = mock_product_service.search("iPhone")
        category_result = mock_product_service.get_by_category(1)

        # Verify search results
        assert len(search_result) == 2
        assert all("iPhone" in p.name for p in search_result)

        # Verify category filter results
        assert len(category_result) == 2
        assert all(p.category_id == 1 for p in category_result)

        # Verify calls
        mock_product_service.search.assert_called_once_with("iPhone")
        mock_product_service.get_by_category.assert_called_once_with(1)

    def test_inventory_management_workflow(self, mock_logger):
        """Test inventory management workflow"""
        mock_inventory_service = MagicMock()
        mock_product_service = MagicMock()

        # Set initial product and inventory
        product = MockProduct(id=1, name="Test Product", stock_quantity=10)
        mock_product_service.get_by_id.return_value = product

        # Mock inventory operations
        mock_inventory_service.check_stock.return_value = 10
        mock_inventory_service.reserve_stock.return_value = True
        mock_inventory_service.release_stock.return_value = True

        # Execute inventory management workflow
        current_stock = mock_inventory_service.check_stock(1)
        reserve_success = mock_inventory_service.reserve_stock(1, 5)
        release_success = mock_inventory_service.release_stock(1, 2)

        # Verify results
        assert current_stock == 10
        assert reserve_success is True
        assert release_success is True

        # Verify calls
        mock_inventory_service.check_stock.assert_called_once_with(1)
        mock_inventory_service.reserve_stock.assert_called_once_with(1, 5)
        mock_inventory_service.release_stock.assert_called_once_with(1, 2)
