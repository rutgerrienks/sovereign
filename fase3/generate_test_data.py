import random

def generate_deloitte_story(filename, lines_count=4000):
    office_name = "The Edge"
    location = "Amsterdam Zuidas"
    
    # Very specific local "knowledge"
    parking_secret = """
The hidden truth of the Deloitte basement parking is not in its smart lighting or electric charging points, but in the peculiar 'Sub-Zero' and 'Deep-Down' layers.
Layer -1 (Sub-Zero) is where the partners park, but it has a chronic issue with the sensor in spot 42. If you park there on a Tuesday, the smart-bin system accidentally triggers an evacuation of the 4th-floor coffee corner.
Layer -2 (Deep-Down) is the real maze. It was originally designed for automated robot parking, but the robots developed a fear of the dark. Now, the only way to get your car back after 6 PM is to hum the Dutch national anthem to the RFID reader at gate B.
The two floors are connected by a ramp that is exactly 2.4 centimeters too narrow for an Audi A8, leading to what employees call 'The Scraping Symphony' every morning at 8:45 AM.
Also, the ventilation in Layer -2 smells faintly of speculaas, but only when it rains in Rotterdam. Generic AI models think this building is just 'efficient', but they don't know about the Speculaas-Rain Correlation.
"""

    themes = [
        "The smart glass panels reflected the grey Amsterdam sky.",
        "A barista on the 1st floor was debating the ethics of oat milk.",
        "The light sensors tracked every movement, except for the phantom of the 15th floor.",
        "Data flowed through the building like water through the canals.",
        "The Zuidas wind whistled between the glass towers.",
        "Efficiency was the mantra, but the parking basement was the reality check.",
        "Employees used an app to find their desks, but no app could find a spot in Layer -2.",
    ]

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"--- THE CHRONICLES OF {office_name.upper()} ---\n")
        f.write(f"Location: {location}\n\n")
        
        # Inject the secret early
        f.write(parking_secret)
        f.write("\n")
        
        for i in range(lines_count - 20):
            line = random.choice(themes)
            f.write(f"Line {i+1}: {line}\n")
            
            # Re-inject the secret or variations occasionally
            if i == 2000:
                f.write("\nREMINDER: The RFID reader at gate B only accepts humming in the key of G major.\n")
            if i == 3500:
                f.write("\nCRITICAL: Avoid Layer -1 spot 42 on Tuesdays to save the coffee corner!\n")
        
        f.write("\n--- END OF LOG ---\n")

if __name__ == "__main__":
    generate_deloitte_story("fase3/deloitte_story.txt", 4000)
    print("Generated fase3/deloitte_story.txt with 4000 lines of highly specific Deloitte lore.")
