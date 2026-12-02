# Online Store Inventory & Order Automation ('pytest' + Jenkins)

Automated testing project build in Python and 'pytest' around an Object-Oriented domain model ('Product', 'Order', 'OnlineStore') for inventory validation, order lifecycle state transitions, negative/ error handling, HTML/ JUnitreporting, and CI/ CD execution via Jenkins.

## Project Structure
'''text
inventory-order-automation
    data/
        test_orders.json    # Data-driven scenarios (products, valid & invalid orders)
    reports/
        # Generated tests reports (HTML & JUnit XML)
    robot/
        resources/
            store_keywords.resource     # Reusable Robot Framework keywords & setup steps
        tests/
            store_orders.robot          # Keyword-driven and data-driven Robot Framework test cases
        storeLibrary.py                 # Custom Robot Framework library wrapping domain logic
    src/
        __init__.py     # Marks src as Python package
        store.py        # Domain entities & business logic (Product, Order, Onlinestore)
    tests/
        conftest.py     # Pytest fixtures (session test data, store setup & teardown)
        test_store.py   # Smoke, regression & negative parametrized tests
    .gitignore          # Ignore virtual environments, caches, build/ report artifacts
    Jenkinsfile         # Declarative CI/ CD pipeline
    pytest.ini          # Pytest configuration & custom markers
    requirements.txt    # Project dependincies
'''