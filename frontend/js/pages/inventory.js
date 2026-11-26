import { listInventory } from "../services/inventory.js";

export async function init() {
  return listInventory();
}
