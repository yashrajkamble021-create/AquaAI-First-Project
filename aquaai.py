
print("================================")
print("       AQUAAI MONITOR")
print("================================")

# Get readings
ph = float(input("Enter pH value: "))
temperature = float(input("Enter temperature (C): "))
oxygen = float(input("Enter dissolved oxygen (mg/L): "))

print("\n----- WATER QUALITY REPORT -----")

if 6.5 <= ph <= 8.5:
    print("pH: Within screening range")
else:
    print("pH: Outside screening range")

print("Temperature:", temperature, "C")

if oxygen >= 5:
    print("Dissolved Oxygen: Good")
else:
    print("Dissolved Oxygen: Low")

print("--------------------------------")
print("AquaAI analysis completed!")
