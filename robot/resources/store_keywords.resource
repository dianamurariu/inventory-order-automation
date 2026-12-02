*** Settings ***
# Import custom Python keyword library robm robot/storeLibrary.py
Library     ../storeLibrary.py

*** Keywords ***
Prepare Clean Store
    # Reset store state and reload initial product before each scenario
    Initialize Store With Default Products