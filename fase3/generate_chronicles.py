import random

# Seed data for structured knowledge
LOCATIONS = [f"Floor {i}" for i in range(1, 16)] + ["Basement -1", "Basement -2", "The Atrium", "The Roof Garden", "The Server Room", "The Gym", "The Secret Sub-Zero Lounge"]
CATEGORIES = ["Operational Protocol", "Facility Management", "Sovereign AI Integration", "Emergency Procedure", "Gastronomic Service", "IT Infrastructure"]

def generate_structured_chronicle(idx):
    loc = random.choice(LOCATIONS)
    cat = random.choice(CATEGORIES)
    
    # Each story now follows a pattern: Fact -> Story -> Protocol
    # This helps RAG find the "Fact" via vector search and the "Story" for context.
    topics = [
        {
            "fact": f"The IoT sensors on {loc} are calibrated to detect laptop fan vibrations.",
            "story": f"Last Tuesday, a junior analyst on {loc} discovered that if they played heavy metal music, the ceiling lights started flashing in sync with the beat. It turned out the sensors thought the building was having a 'thermal event'.",
            "protocol": f"To stabilize the lighting on {loc} during high-intensity work, avoid music above 80bpm or use noise-canceling headphones to dampen the ambient vibration."
        },
        {
            "fact": f"The espresso machines at {loc} use a predictive algorithm for bean grinding.",
            "story": f"Legend says the machine on {loc} once predicted a partner's resignation based on how many double-shots they ordered in a single hour. The machine started playing a funeral march whenever they approached.",
            "protocol": f"To bypass the predictive 'judgment' of the coffee machine on {loc}, say 'Requesting data-fuel' before pressing the button."
        },
        {
            "fact": f"The air filtration system in {loc} is linked to the Amsterdam weather satellite.",
            "story": f"During a recent freak storm, the vents in {loc} accidentally reversed, sucking in the smell of a nearby stroopwafel stand. For three hours, the entire floor smelled like a carnival, leading to a 15% increase in productivity.",
            "protocol": f"If you smell caramel on {loc}, it means rain is coming to Amsterdam. Close the smart-windows immediately."
        },
        {
            "fact": f"Parking Layer -2 uses experimental sound-frequency docking for the robots.",
            "story": f"A delivery driver once accidentally played a techno track near the robot dock. The robots started a synchronized dance routine instead of parking the cars, creating a 3-car pileup of very neatly aligned Audis.",
            "protocol": f"Only hum in the key of G-Major at Gate B. Any other frequency may trigger the 'Dance Protocol' and delay your exit."
        },
        {
            "fact": f"The Monstera plants on {loc} act as natural Wi-Fi signal diffusers.",
            "story": f"An IT audit found that the best signal in the building is actually *inside* the large Monstera plant on {loc}. One consultant was caught trying to work from inside the pot to finish a download.",
            "protocol": f"For maximum bandwidth on {loc}, sit exactly 1.2 meters from the nearest large leaf. Do not attempt to sit in the soil."
        }
    ]
    
    topic = random.choice(topics)
    
    return f"""--- DOCUMENT ID: DELOITTE-EDGE-{idx:03d} ---
Topic: {cat}
Primary Location: {loc}
Technical Fact: {topic['fact']}

Background Story:
{topic['story']}

Official Protocol:
{topic['protocol']}
--- END OF DOCUMENT ---
"""

with open("fase3/deloitte_chronicles_100.txt", "w", encoding="utf-8") as f:
    for i in range(1, 101):
        f.write(generate_structured_chronicle(i))
        f.write("\n")

print("Generated 100 RAG-optimized chronicles in fase3/deloitte_chronicles_100.txt")
