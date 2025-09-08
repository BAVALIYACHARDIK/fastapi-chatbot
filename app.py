from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from chatbot import SimpleChatbot
import uvicorn

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Set up templates
templates = Jinja2Templates(directory="templates")

class Query(BaseModel):
    query: str

# --- CHATBOT SETUP ---
# Define your knowledge base - Tomato Plant Diseases, Pesticides, and Soil Tips
my_faq = [
    {'question': 'How treat tomato blight disease?', 'answer': 'Use copper fungicide spray early morning.'},
    {'question': 'Best soil pH for tomatoes?', 'answer': 'Maintain soil pH between 6.0-6.8.'},
    {'question': 'Organic pesticide for tomato hornworms?', 'answer': 'Apply Bacillus thuringiensis (Bt) spray.'},
    {'question': 'How prevent tomato leaf curl?', 'answer': 'Ensure consistent watering and mulching.'},
    {'question': 'Best fertilizer for tomato plants?', 'answer': 'Use 10-10-10 balanced fertilizer.'},
    {'question': 'How control tomato aphids naturally?', 'answer': 'Spray neem oil or insecticidal soap.'},
    {'question': 'Signs of tomato mosaic virus?', 'answer': 'Yellow mottled leaves and stunted growth.'},
    {'question': 'How improve clay soil drainage?', 'answer': 'Add compost and perlite mixture.'},
    {'question': 'Natural remedy for powdery mildew?', 'answer': 'Spray baking soda water solution.'},
    {'question': 'How prevent tomato cracking?', 'answer': 'Maintain consistent soil moisture levels.'},
    {'question': 'Best mulch for tomato plants?', 'answer': 'Use organic straw or wood chips.'},
    {'question': 'How treat bacterial wilt disease?', 'answer': 'Remove infected plants and rotate crops.'},
    {'question': 'Organic slug control for tomatoes?', 'answer': 'Use diatomaceous earth around plants.'},
    {'question': 'How test soil nutrients naturally?', 'answer': 'Use home soil testing kits.'},
    {'question': 'Best companion plants for tomatoes?', 'answer': 'Plant basil, carrots, or marigolds.'},
    {'question': 'How prevent tomato septoria leaf spot?', 'answer': 'Avoid overhead watering and mulch.'},
    {'question': 'Organic solution for spider mites?', 'answer': 'Spray with miticide or predatory mites.'},
    {'question': 'How increase soil organic matter?', 'answer': 'Add compost and aged manure regularly.'},
    {'question': 'Signs of tomato calcium deficiency?', 'answer': 'Blossom end rot on fruit bottoms.'},
    {'question': 'How control tomato cutworms naturally?', 'answer': 'Use cardboard collars around stems.'},
    {'question': 'Best watering schedule for tomatoes?', 'answer': 'Water deeply twice weekly mornings.'},
    {'question': 'How treat tomato early blight?', 'answer': 'Apply chlorothalonil fungicide preventively.'},
    {'question': 'Natural deterrent for tomato pests?', 'answer': 'Plant marigolds and use row covers.'},
    {'question': 'How prepare soil before planting?', 'answer': 'Till deeply and add organic compost.'},
    {'question': 'Signs of tomato nutrient burn?', 'answer': 'Brown leaf edges and yellowing tips.'},
    {'question': 'How prevent tomato fusarium wilt?', 'answer': 'Use resistant varieties and crop rotation.'},
    {'question': 'Organic treatment for white flies?', 'answer': 'Use yellow sticky traps and neem.'},
    {'question': 'How improve sandy soil retention?', 'answer': 'Add compost and organic matter.'},
    {'question': 'Best time to plant tomatoes?', 'answer': 'After last frost in warm soil.'},
    {'question': 'How control tomato root knot?', 'answer': 'Use beneficial nematodes in soil.'},
    {'question': 'Signs of magnesium deficiency tomatoes?', 'answer': 'Yellow leaves with green veins.'},
    {'question': 'How prevent tomato damping off?', 'answer': 'Use sterile soil and avoid overwatering.'},
    {'question': 'Natural fungicide for tomato plants?', 'answer': 'Mix copper sulfate with lime.'},
    {'question': 'How space tomato plants correctly?', 'answer': 'Space 24-36 inches apart rows.'},
    {'question': 'Best organic soil amendments tomatoes?', 'answer': 'Compost, bone meal, and kelp.'},
    {'question': 'How identify tomato leaf miners?', 'answer': 'Look for white winding leaf trails.'},
    {'question': 'Treatment for tomato black rot?', 'answer': 'Remove infected parts, apply copper.'},
    {'question': 'How maintain proper soil moisture?', 'answer': 'Use drip irrigation and mulching.'},
    {'question': 'Signs of tomato phosphorus deficiency?', 'answer': 'Purple leaf undersides and stems.'},
    {'question': 'How prevent tomato stalk rot?', 'answer': 'Ensure good drainage and air circulation.'},
    {'question': 'Natural predators for tomato pests?', 'answer': 'Ladybugs, lacewings, and predatory wasps.'},
    {'question': 'How prepare compost for tomatoes?', 'answer': 'Mix green and brown materials equally.'},
    {'question': 'Best pruning technique for tomatoes?', 'answer': 'Remove suckers and lower leaves.'},
    {'question': 'How control tomato flea beetles?', 'answer': 'Use floating row covers early season.'},
    {'question': 'Signs of tomato potassium deficiency?', 'answer': 'Yellow leaf edges turning brown.'},
    {'question': 'How prevent tomato anthracnose disease?', 'answer': 'Rotate crops and use drip irrigation.'},
    {'question': 'Organic treatment for tomato thrips?', 'answer': 'Apply beneficial predatory mites regularly.'},
    {'question': 'How maintain soil temperature tomatoes?', 'answer': 'Use black plastic mulch covers.'},
    {'question': 'Best container soil for tomatoes?', 'answer': 'Well-draining potting mix with compost.'},
    {'question': 'How identify tomato bacterial speck?', 'answer': 'Small dark spots with yellow halos.'},
    {'question': 'Natural way control tomato psyllids?', 'answer': 'Use reflective mulch and sticky traps.'},
    {'question': 'How improve soil structure naturally?', 'answer': 'Add organic matter and avoid compaction.'},
    {'question': 'Signs of tomato iron deficiency?', 'answer': 'New leaves yellow with green veins.'},
    {'question': 'How prevent tomato collar rot?', 'answer': 'Plant in well-drained raised beds.'},
    {'question': 'Organic spray for tomato diseases?', 'answer': 'Mix milk with water solution.'},
    {'question': 'How maintain soil fertility naturally?', 'answer': 'Rotate crops and add green manure.'},
    {'question': 'Best support system for tomatoes?', 'answer': 'Use sturdy cages or stake systems.'},
    {'question': 'How control tomato stink bugs?', 'answer': 'Hand pick and use pheromone traps.'},
    {'question': 'Signs of tomato sulfur deficiency?', 'answer': 'New leaves turn pale yellow.'},
    {'question': 'How treat tomato gray mold?', 'answer': 'Improve air circulation, remove debris.'},
    {'question': 'Natural mulch alternatives for tomatoes?', 'answer': 'Grass clippings, leaves, or newspaper.'},
    {'question': 'How test soil drainage properly?', 'answer': 'Dig hole, fill with water.'},
    {'question': 'Best organic tomato pest deterrent?', 'answer': 'Companion plant with aromatic herbs.'},
    {'question': 'How identify tomato yellow leaf curl?', 'answer': 'Leaves curl upward and turn yellow.'},
    {'question': 'Treatment for tomato canker disease?', 'answer': 'Remove infected plants and sterilize tools.'},
    {'question': 'How improve soil aeration naturally?', 'answer': 'Add coarse sand and organic matter.'},
    {'question': 'Signs of tomato boron deficiency?', 'answer': 'Thick, brittle leaves and poor fruit.'},
    {'question': 'How prevent tomato root rot?', 'answer': 'Ensure proper drainage and soil health.'},
    {'question': 'Organic solution for tomato leaf hoppers?', 'answer': 'Use insecticidal soap spray regularly.'},
    {'question': 'How maintain consistent soil temperature?', 'answer': 'Use mulch and row covers.'},
    {'question': 'Best time harvest tomato seeds?', 'answer': 'From fully ripe, healthy fruits.'},
    {'question': 'How control tomato colorado beetles?', 'answer': 'Hand pick adults and destroy eggs.'},
    {'question': 'Signs of tomato zinc deficiency?', 'answer': 'Small leaves with bronze spots.'},
    {'question': 'How treat tomato brown rot?', 'answer': 'Remove infected fruit and improve drainage.'},
    {'question': 'Natural way enrich poor soil?', 'answer': 'Add aged manure and compost.'},
    {'question': 'How identify tomato late blight?', 'answer': 'Dark lesions spreading on leaves rapidly.'},
    {'question': 'Best organic tomato fertilizer schedule?', 'answer': 'Feed monthly with compost tea.'},
    {'question': 'How prevent tomato blossom drop?', 'answer': 'Maintain consistent watering and temperature.'},
    {'question': 'Natural treatment for tomato scale insects?', 'answer': 'Apply horticultural oil spray.'},
    {'question': 'How improve heavy clay soil?', 'answer': 'Add sand, compost, and gypsum.'},
    {'question': 'Signs of tomato manganese deficiency?', 'answer': 'Yellowing between leaf veins.'},
    {'question': 'How control tomato wireworms naturally?', 'answer': 'Use potato trap baits underground.'},
    {'question': 'Best pH testing method soil?', 'answer': 'Use digital pH meter or strips.'},
    {'question': 'How treat tomato target spot?', 'answer': 'Apply fungicide and improve air circulation.'},
    {'question': 'Organic deterrent for tomato rabbits?', 'answer': 'Use mesh fencing and repellent sprays.'},
    {'question': 'How prepare soil for season?', 'answer': 'Test, amend, and till thoroughly.'},
    {'question': 'Signs of tomato copper deficiency?', 'answer': 'New leaves pale and wilting.'},
    {'question': 'How prevent tomato fruit cracking?', 'answer': 'Maintain even soil moisture consistently.'},
    {'question': 'Natural way control tomato nematodes?', 'answer': 'Plant marigolds and rotate crops.'},
    {'question': 'How improve soil water retention?', 'answer': 'Add organic matter and mulch.'},
    {'question': 'Best storage method tomato seeds?', 'answer': 'Dry completely, store in cool place.'},
    {'question': 'How identify tomato tobacco mosaic?', 'answer': 'Mottled leaves with light patterns.'},
    {'question': 'Treatment for tomato stem canker?', 'answer': 'Prune infected areas, apply copper fungicide.'},
    {'question': 'How maintain soil health naturally?', 'answer': 'Use cover crops and minimal tilling.'},
    {'question': 'Signs of tomato molybdenum deficiency?', 'answer': 'Old leaves yellow, cup-shaped edges.'},
    {'question': 'How control tomato leaf curl virus?', 'answer': 'Control whitefly vectors and remove plants.'},
    {'question': 'Organic treatment for tomato mealybugs?', 'answer': 'Apply alcohol solution with cotton swabs.'},
    {'question': 'How balance soil nutrients naturally?', 'answer': 'Use diverse organic amendments regularly.'},
    {'question': 'Best mulching depth for tomatoes?', 'answer': 'Apply 2-3 inches around plants.'},
    {'question': 'How prevent tomato sunscald damage?', 'answer': 'Provide shade cloth during heat waves.'},
    {'question': 'Natural solution for tomato spider mites?', 'answer': 'Increase humidity, use predatory insects.'},
    {'question': 'How improve soil microbial activity?', 'answer': 'Add compost and avoid chemical pesticides.'},
    {'question': 'Signs of tomato chlorine toxicity?', 'answer': 'Leaf burn and stunted growth.'},
    {'question': 'How treat tomato bacterial canker?', 'answer': 'Remove infected plants, rotate crops.'},
    {'question': 'Best watering technique for tomatoes?', 'answer': 'Water at soil level, avoid leaves.'}
]

# Initialize chatbot at startup
bot = SimpleChatbot(auto_init=False)

@app.on_event("startup")
async def startup_event():
    """Build index on startup."""
    print("✅ Simple chatbot initialized!")
    bot.build_index(my_faq)

# --- END CHATBOT SETUP ---

@app.post('/chat')
def chat(query: Query):
    answer = bot.get_answer(query.query)
    return {'answer': answer}

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

if __name__ == '__main__':
    host = '0.0.0.0'
    port = 8003
    
    print(f"\n🚀 Starting FastAPI server...")
    print(f"🌐 Your chatbot will be available at: http://localhost:{port}")
    
    uvicorn.run(app, host=host, port=port)