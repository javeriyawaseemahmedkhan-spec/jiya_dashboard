
import csv
import os


def load_data(filename):
  if not os.path.exists(filename):
    print(f"Error: {filename} not found!")
    return []
  with open(filename, mode="r", encoding="utf-8") as file:
    return list(csv.DictReader(file))


def get_rating(provider):
  for key in ["rating", "avg_rating", "provider_rating", "ratings"]:
    if key in provider and provider[key]:
      try:
        return float(provider[key])
      except ValueError:
        return 0.0
  return 0.0


def save_estimate(record):
  filename = "saved_estimates.csv"
  file_exists = os.path.exists(filename)
  fields = [
      "customer_name",
      "service_id",
      "service_name",
      "area",
      "avg_price_pkr",
      "urgent_price_pkr",
      "cancel_fee_pkr",
      "providers_found",
  ]
  with open(filename, mode="a", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    if not file_exists:
      writer.writeheader()
    writer.writerow(record)


def save_text_report(report_text):
  with open("estimate_report.txt", mode="a", encoding="utf-8") as file:
    file.write(report_text + "\n")


def add_estimate(services, providers):
  print("\n--- Available Services ---")
  for s in services:
    print(
        f"{s['service_id']}: {s['service_name']} (Rs. {s['min_price_pkr']} -"
        f" {s['max_price_pkr']})"
    )

  customer = input("\nEnter customer name: ").strip()
  if not customer:
    print("Error: Customer name cannot be empty!")
    return

  sid = input("Enter Service ID (e.g., S001): ").strip().upper()
  selected_service = None
  for s in services:
    if s["service_id"].upper() == sid:
      selected_service = s
      break

  if not selected_service:
    print("Error: Invalid Service ID! Please select a valid ID from the list.")
    return

  area = input("Enter area (e.g., DHA, Gulshan-e-Iqbal): ").strip()
  if not area:
    print("Error: Area cannot be empty!")
    return

  # Cost Calculations
  min_p = float(selected_service["min_price_pkr"])
  max_p = float(selected_service["max_price_pkr"])
  avg_p = (min_p + max_p) / 2
  urgent_p = avg_p * 1.10  # 10% urgent charge
  cancel_fee = avg_p * 0.15  # 15% late-cancellation fee

  # Area-wise Verified Providers Search
  matched_providers = []
  for p in providers:
    areas_text = str(
        p.get("areas_served", p.get("area", p.get("city_area", "")))
    ).lower()
    verified_val = str(p.get("verified", p.get("is_verified", "true"))).lower()
    if area.lower() in areas_text and verified_val in ["true", "yes", "1"]:
      matched_providers.append(p)

  matched_providers.sort(key=get_rating, reverse=True)

  # Build Output Receipt
  lines = [
      "\n========================================",
      f"ESTIMATE FOR {customer.upper()} ({selected_service['service_name']})",
      "========================================",
      f"Price Range      : Rs. {int(min_p)} - Rs. {int(max_p)}",
      f"Average Cost     : Rs. {int(avg_p)}",
      f"Urgent (+10%)    : Rs. {int(urgent_p)}",
      f"Late Cancel (15%): Rs. {int(cancel_fee)}",
      f"\nVerified Providers in '{area}': {len(matched_providers)}",
  ]
  for p in matched_providers[:3]:
    p_name = p.get("name", p.get("provider_name", "Unknown"))
    p_phone = p.get("phone", p.get("contact", p.get("phone_number", "N/A")))
    lines.append(f" - {p_name} | Rating: {get_rating(p)} | Phone: {p_phone}")
  lines.append("========================================\n")

  report_output = "\n".join(lines)
  print(report_output)
  save_text_report(report_output)

  record = {
      "customer_name": customer,
      "service_id": sid,
      "service_name": selected_service["service_name"],
      "area": area,
      "avg_price_pkr": int(avg_p),
      "urgent_price_pkr": int(urgent_p),
      "cancel_fee_pkr": int(cancel_fee),
      "providers_found": len(matched_providers),
  }
  save_estimate(record)
  print("Saved to 'saved_estimates.csv' and 'estimate_report.txt'!")


def view_saved():
  data = load_data("saved_estimates.csv")
  if not data:
    print("\nNo saved estimates found yet.")
    return
  print("\n--- Saved Estimates ---")
  for row in data:
    print(
        f"{row['customer_name']} | {row['service_name']} ({row['area']}) | Avg:"
        f" Rs. {row['avg_price_pkr']} | Cancel Fee: Rs."
        f" {row['cancel_fee_pkr']}"
    )


def main():
  services = load_data("services.csv")
  providers = load_data("providers.csv")
  if not services or not providers:
    return

  while True:
    print("\n=== SAHULAT COST ESTIMATOR & PROVIDER FINDER ===")
    print("1. Add New Cost Estimate")
    print("2. View Saved Estimates")
    print("3. Exit")
    choice = input("Select an option (1/2/3): ").strip()

    if choice == "1":
      add_estimate(services, providers)
    elif choice == "2":
      view_saved()
    elif choice == "3":
      print("Thank you for using Sahulat!")
      break
    else:
      print("Invalid option! Please enter 1, 2, or 3.")


if __name__ == "__main__":
  main()