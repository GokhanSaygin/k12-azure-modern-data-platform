resource "azurerm_resource_group" "k12" {
  name     = "rg-k12-data-platform"
  location = "East US"
}

resource "azurerm_storage_account" "k12" {
  name                     = "k12dataplatform"
  resource_group_name      = azurerm_resource_group.k12.name
  location                 = azurerm_resource_group.k12.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  account_kind             = "StorageV2"
  allow_nested_items_to_be_public = false

  https_traffic_only_enabled = true
}

resource "azurerm_storage_container" "raw" {
  name                  = "raw"
  storage_account_id    = azurerm_storage_account.k12.id
  container_access_type = "private"
}

resource "azurerm_data_factory" "k12" {
  name                = "adf-k12-data-platform"
  location            = azurerm_resource_group.k12.location
  resource_group_name = azurerm_resource_group.k12.name

  public_network_enabled = true

  identity {
    type = "SystemAssigned"
  }

  tags = {
    project = "\tk12-data-platform"
  }
}