"""Structured agricultural knowledge base covering all 38 PlantVillage classes
in models/labels.json. Used to ground the local Ollama assistant and provide
safe, non-fabricated guidance (no invented pesticide dosages)."""

from __future__ import annotations

import re
from typing import Dict, Any

# Generic safe template per disease type to avoid repeating boilerplate while
# still giving accurate, specific guidance for every single class in labels.json.
DISEASE_INFO: Dict[str, Dict[str, Any]] = {
    "Apple___Apple_scab": {
        "crop": "Apple",
        "disease": "Apple Scab",
        "healthy": False,
        "summary": "A common fungal disease causing olive-green to dark scabby spots on leaves and fruit.",
        "causes": ["Venturia inaequalis fungus", "Cool, wet spring weather and long leaf wetness", "Overwintered fallen infected leaves"],
        "symptoms": ["Olive-green or brown velvety spots on leaves", "Yellowing and early leaf drop", "Cracked or corky scabs on fruit"],
        "management": ["Rake and remove fallen infected leaves away from the orchard", "Prune canopy to improve sunlight and airflow", "Consult a local agricultural extension officer before applying any registered fungicide; always follow label instructions"],
        "prevention": ["Choose scab-resistant apple varieties when planting", "Avoid overhead watering late in the day", "Maintain balanced fertilization and orchard sanitation"],
    },
    "Apple___Black_rot": {
        "crop": "Apple",
        "disease": "Apple Black Rot",
        "healthy": False,
        "summary": "A fungal disease affecting leaves, fruit, and branches, often entering through wounds or dead wood.",
        "causes": ["Botryosphaeria obtusa fungus", "Warm, humid weather", "Dead twigs, pruning wounds, or mummified fruit left on trees"],
        "symptoms": ["Frogeye leaf spots (brown center with purple border)", "Dark rotting patches on fruit with concentric rings", "Cankers on branches and twigs"],
        "management": ["Prune out dead wood, cankers, and remove mummified fruits", "Destroy removed infected plant material safely away from the field", "Confirm with a local horticultural expert before any fungicide spray"],
        "prevention": ["Protect trees from mechanical injury and insect damage", "Sanitize pruning tools between trees", "Ensure good air circulation in the canopy"],
    },
    "Apple___Cedar_apple_rust": {
        "crop": "Apple",
        "disease": "Cedar Apple Rust",
        "healthy": False,
        "summary": "A fungal rust disease that requires both apple and juniper/cedar hosts to complete its lifecycle.",
        "causes": ["Gymnosporangium juniperi-virginianae fungus", "Spring rain releasing spores from nearby cedar/juniper galls", "Humid, mild temperatures"],
        "symptoms": ["Bright yellow-orange spots on upper leaf surfaces", "Tiny tube-like spore structures on leaf undersides", "Early yellowing and leaf drop"],
        "management": ["Remove visible orange galls from nearby ornamental cedar/juniper if practical", "Pick off heavily affected leaves on small trees", "Check with a local agricultural officer for approved protective options"],
        "prevention": ["Plant rust-resistant apple cultivars", "Avoid planting apples right next to cedar or juniper trees", "Maintain healthy tree vigor with proper watering and nutrition"],
    },
    "Apple___healthy": {
        "crop": "Apple",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The leaf appears healthy with no obvious disease spots detected by the model.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Uniform green color without dark spots, rust, or powdery coating"],
        "management": ["Continue regular monitoring of both sides of leaves", "Maintain balanced soil nutrients and steady irrigation"],
        "prevention": ["Prune annually for airflow", "Clear fallen leaves at the end of the season", "Inspect trees weekly during wet weather"],
    },
    "Blueberry___healthy": {
        "crop": "Blueberry",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The leaf appears healthy with no visible signs of disease.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Clean green foliage without spotting or scorching"],
        "management": ["Keep soil evenly moist and properly acidic", "Continue routine weekly scouting"],
        "prevention": ["Use organic mulch to conserve moisture and suppress weeds", "Avoid waterlogging around roots"],
    },
    "Cherry_(including_sour)___Powdery_mildew": {
        "crop": "Cherry",
        "disease": "Powdery Mildew",
        "healthy": False,
        "summary": "A fungal disease creating a white powdery coating on young leaves and shoots.",
        "causes": ["Podosphaera clandestina fungus", "Warm days with cool humid nights", "Dense canopy and excess soft nitrogen growth"],
        "symptoms": ["White powdery patches on leaves and young tips", "Curling, cupping, or distorted leaves", "Reduced shoot growth"],
        "management": ["Prune dense inner shoots to increase airflow", "Remove badly infected shoot tips safely", "Consult a local agricultural expert regarding safe sulfur or bio-fungicide options; follow label directions"],
        "prevention": ["Avoid excessive nitrogen fertilizer", "Water at the base rather than wetting leaves", "Choose less susceptible varieties when replanting"],
    },
    "Cherry_(including_sour)___healthy": {
        "crop": "Cherry",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The leaf appears healthy with no signs of powdery mildew or spotting.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Healthy green leaf surface and normal shape"],
        "management": ["Maintain regular irrigation and canopy care", "Scout young shoots periodically for pests or mildew"],
        "prevention": ["Provide good spacing and airflow", "Keep orchard floor clean"],
    },
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "crop": "Corn (Maize)",
        "disease": "Gray Leaf Spot (Cercospora Leaf Spot)",
        "healthy": False,
        "summary": "A fungal leaf disease causing rectangular gray-to-tan lesions between leaf veins.",
        "causes": ["Cercospora zeae-maydis fungus", "Prolonged warm, humid conditions and heavy dew", "Infected maize residue left on the soil surface"],
        "symptoms": ["Narrow rectangular gray or tan spots limited by leaf veins", "Spots merge into large blighted areas on lower leaves", "Premature leaf drying reducing grain fill"],
        "management": ["Monitor disease spread especially before tasseling", "Remove or plow under crop debris after harvest", "Consult your local Krishi Vigyan Kendra (KVK) or agronomist before any fungicide decision"],
        "prevention": ["Rotate maize with non-host crops like legumes", "Select tolerant/resistant maize hybrids", "Avoid overly dense planting"],
    },
    "Corn_(maize)___Common_rust_": {
        "crop": "Corn (Maize)",
        "disease": "Common Rust",
        "healthy": False,
        "summary": "A fungal disease producing reddish-brown powdery pustules on both leaf surfaces.",
        "causes": ["Puccinia sorghi fungus", "Wind-blown spores from other fields", "Cool, moist weather (16–23°C) with dew"],
        "symptoms": ["Small cinnamon-brown oval pustules on upper and lower leaves", "Powdery rust spores rub off on fingers", "Severe infection turns leaves yellow and dry"],
        "management": ["Assess whether pustules are only mild on older leaves (mild cases often need no spray)", "Ask a local agricultural officer if infection spreads rapidly onto upper leaves before grain filling"],
        "prevention": ["Grow rust-resistant maize hybrids", "Plant at the recommended seasonal window", "Scout fields early during cool humid spells"],
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "crop": "Corn (Maize)",
        "disease": "Northern Leaf Blight",
        "healthy": False,
        "summary": "A fungal disease causing long, cigar-shaped gray-green to tan lesions on corn leaves.",
        "causes": ["Exserohilum turcicum fungus", "Moderate temperatures with heavy dew or frequent rain", "Overwintering crop debris"],
        "symptoms": ["Long elliptical, cigar-shaped gray-green spots turning tan", "Dark spore growth in humid weather", "Leaves dry out starting from lower canopy"],
        "management": ["Manage crop residue after harvest to lower future inoculum", "Consult a local agricultural expert if lesions appear on upper ear leaves before silking"],
        "prevention": ["Plant resistant hybrids", "Rotate with pulses or oilseeds", "Maintain balanced potassium and nitrogen nutrition"],
    },
    "Corn_(maize)___healthy": {
        "crop": "Corn (Maize)",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The maize leaf looks healthy without clear signs of rust or blight.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Rich green color with clean leaf veins"],
        "management": ["Continue balanced fertilization and timely irrigation", "Check lower leaves weekly during humid weather"],
        "prevention": ["Practice crop rotation", "Keep field edges weed-free"],
    },
    "Grape___Black_rot": {
        "crop": "Grape",
        "disease": "Black Rot",
        "healthy": False,
        "summary": "A fungal disease causing reddish-brown leaf spots and shriveled black mummified berries.",
        "causes": ["Guignardia bidwellii fungus", "Warm, rainy, and humid spring/summer weather", "Old mummified berries and infected tendrils"],
        "symptoms": ["Round tan-to-brown leaf spots with darker borders and tiny black dots", "Berries turn brown, then shrivel into hard black mummies"],
        "management": ["Remove and destroy mummified berries and badly spotted leaves", "Prune to open the canopy so clusters dry faster", "Speak with a local viticulture expert before using any registered fungicide; follow label rules"],
        "prevention": ["Maintain wide spacing and good trellising", "Sanitize vineyard floor after pruning", "Avoid overhead irrigation"],
    },
    "Grape___Esca_(Black_Measles)": {
        "crop": "Grape",
        "disease": "Esca (Black Measles)",
        "healthy": False,
        "summary": "A complex fungal trunk disease affecting vines, leaves, and fruit quality.",
        "causes": ["Wood-decay fungi entering through large pruning wounds", "Stress from drought or poor drainage", "Older vine age"],
        "symptoms": ["Tiger-stripe yellowing or reddish bands between green leaf veins", "Small dark spots on berries (measles look)", "Sudden wilting of shoots in hot weather"],
        "management": ["Prune out dead cordons/wood cleanly back to healthy tissue", "Protect large pruning cuts as recommended by a local agricultural specialist", "Avoid severe water stress; chemical sprays alone rarely cure trunk disease"],
        "prevention": ["Prune during dry weather and disinfect tools", "Avoid unnecessarily large pruning wounds", "Remove severely declining vines to reduce spread"],
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "crop": "Grape",
        "disease": "Leaf Blight (Isariopsis Leaf Spot)",
        "healthy": False,
        "summary": "A fungal leaf-spot disease causing irregular dark brown blotches and premature leaf fall.",
        "causes": ["Pseudocercospora vitis (Isariopsis) fungus", "High humidity, rain splash, and dense foliage", "Infected fallen leaves left on the ground"],
        "symptoms": ["Dark brown irregular or angular spots on upper leaf surfaces", "Yellowing around blotches", "Leaves dry, curl, and fall early, weakening the vine"],
        "management": ["Collect and safely dispose of fallen infected leaves", "Thin excess shoots to boost airflow and drying", "Check with a local horticulture officer for suitable registered fungicides or bio-control options; always follow label instructions"],
        "prevention": ["Water at the soil base instead of overhead", "Ensure proper vine training and spacing", "Monitor lower leaves closely after rainy weeks"],
    },
    "Grape___healthy": {
        "crop": "Grape",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The grape leaf appears healthy without dark spots or blight symptoms.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Clear green leaves with healthy margins"],
        "management": ["Continue balanced irrigation and canopy management", "Inspect undersides of leaves weekly"],
        "prevention": ["Keep rows airy and clean of fallen debris", "Sanitize pruning shears between plants"],
    },
    "Orange___Haunglongbing_(Citrus_greening)": {
        "crop": "Orange / Citrus",
        "disease": "Huanglongbing (Citrus Greening)",
        "healthy": False,
        "summary": "A serious bacterial disease spread by Asian citrus psyllids that causes yellowing and poor fruit.",
        "causes": ["Candidatus Liberibacter bacteria", "Spread by tiny sucking insects (citrus psyllids) or infected grafting material"],
        "symptoms": ["Blotchy, uneven yellowing of leaves (not symmetrical across the midrib)", "Small, lopsided, bitter fruit that stays green at the bottom", "Twig dieback and declining yield"],
        "management": ["There is no known chemical cure for citrus greening; get confirmation from an agricultural officer immediately", "Monitor and manage citrus psyllid insects as guided by local extension experts", "Remove confirmed infected trees to protect healthy nearby citrus trees"],
        "prevention": ["Plant only certified disease-free nursery saplings", "Inspect new shoots frequently for psyllids", "Do not move cuttings from unverified or symptomatic orchards"],
    },
    "Peach___Bacterial_spot": {
        "crop": "Peach",
        "disease": "Bacterial Spot",
        "healthy": False,
        "summary": "A bacterial infection causing dark angular spots that may drop out, leaving shot-holes in leaves.",
        "causes": ["Xanthomonas arboricola pv. pruni bacteria", "Warm, windy, rainy weather pushing bacteria into leaf pores", "Sandy soils or stressed trees"],
        "symptoms": ["Small water-soaked dark purple/brown spots on leaves", "Centers drop out creating a shot-hole appearance", "Yellowing and early leaf fall"],
        "management": ["Avoid overhead irrigation and working in wet trees", "Support tree vigor with balanced nutrients", "Ask a local horticulture specialist about registered preventive options; follow label guidance"],
        "prevention": ["Select tolerant varieties", "Establish windbreaks to reduce wind-blown sand injury", "Prune for rapid leaf drying"],
    },
    "Peach___healthy": {
        "crop": "Peach",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The peach leaf appears healthy with no bacterial spots or discoloration.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Smooth, uniformly green leaves"],
        "management": ["Maintain steady watering and balanced soil nutrition", "Continue routine orchard checks"],
        "prevention": ["Prune for open airflow", "Remove dropped debris after season"],
    },
    "Pepper,_bell___Bacterial_spot": {
        "crop": "Bell Pepper / Capsicum",
        "disease": "Bacterial Spot",
        "healthy": False,
        "summary": "A bacterial disease causing water-soaked, dark spots on leaves and scabby spots on fruits.",
        "causes": ["Xanthomonas bacteria", "Warm, humid weather and rain/overhead watering splash", "Infected seeds or transplants"],
        "symptoms": ["Small dark water-soaked spots that turn brown with yellow halos", "Ragged leaf edges and heavy leaf drop", "Raised scabby spots on peppers"],
        "management": ["Remove severely infected leaves and avoid touching wet plants", "Stop overhead watering and switch to root-zone/drip irrigation", "Consult a local agricultural expert for safe registered treatments; follow label instructions"],
        "prevention": ["Use certified disease-free seeds or seedlings", "Rotate away from tomato, chilli, and potato for 2–3 years", "Keep spacing wide for fast drying"],
    },
    "Pepper,_bell___healthy": {
        "crop": "Bell Pepper / Capsicum",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The bell pepper leaf appears healthy and free from visible spots.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Glossy green foliage without lesions or curling"],
        "management": ["Continue drip/base irrigation and balanced fertilization", "Scout undersides of leaves for thrips, mites, or spots"],
        "prevention": ["Maintain good spacing and weed control", "Practice crop rotation"],
    },
    "Potato___Early_blight": {
        "crop": "Potato",
        "disease": "Early Blight",
        "healthy": False,
        "summary": "A fungal disease forming dark brown target-ring spots starting on older lower leaves.",
        "causes": ["Alternaria solani fungus", "Warm weather alternating with heavy dew or rain", "Nutrient-stressed plants or soil splash"],
        "symptoms": ["Brown circular spots with concentric target-like rings", "Yellow halo around spots", "Older lower leaves dry up prematurely"],
        "management": ["Remove badly affected lower leaves safely", "Avoid overhead irrigation late in the day", "Confirm with a local agronomist before applying any registered fungicide; always follow label instructions"],
        "prevention": ["Use certified healthy seed tubers", "Rotate potato with non-solanaceous crops", "Maintain adequate nitrogen and potassium"],
    },
    "Potato___Late_blight": {
        "crop": "Potato",
        "disease": "Late Blight",
        "healthy": False,
        "summary": "A fast-spreading water-mold disease that can destroy potato leaves and tubers quickly in cool, wet weather.",
        "causes": ["Phytophthora infestans pathogen", "Cool, damp, cloudy, humid weather", "Wind-blown spores from nearby fields or infected seed tubers"],
        "symptoms": ["Large irregular dark green to brown water-soaked blotches", "White fuzzy growth on leaf undersides during damp mornings", "Rapid rotting of stems and tubers"],
        "management": ["Act quickly: inspect the whole field and contact your local agricultural extension office immediately", "Remove and bury/destroy isolated severely infected plants away from healthy rows", "Only use locally approved fungicides strictly as directed on the label"],
        "prevention": ["Plant certified blight-free seed tubers and resistant varieties", "Avoid excess watering and hill soil well over tubers", "Do not leave cull piles near fields"],
    },
    "Potato___healthy": {
        "crop": "Potato",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The potato leaf appears healthy without blight lesions.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Firm, green leaves without brown blotches or yellowing"],
        "management": ["Continue proper hilling and balanced irrigation", "Scout weekly, especially during cool damp weather"],
        "prevention": ["Use certified seed tubers", "Practice crop rotation"],
    },
    "Raspberry___healthy": {
        "crop": "Raspberry",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The raspberry leaf appears healthy.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Green foliage free from spots or curling"],
        "management": ["Maintain steady soil moisture and clean mulching"],
        "prevention": ["Prune old canes after harvest for good airflow"],
    },
    "Soybean___healthy": {
        "crop": "Soybean",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The soybean leaf appears healthy with no visible disease spots.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Healthy uniform green leaves"],
        "management": ["Monitor regularly for leaf-eating pests and fungal spots", "Keep drainage clear"],
        "prevention": ["Rotate with cereal crops", "Use quality treated seed"],
    },
    "Squash___Powdery_mildew": {
        "crop": "Squash / Pumpkin",
        "disease": "Powdery Mildew",
        "healthy": False,
        "summary": "A fungal disease coating leaves in white powdery spots that weaken vines and reduce fruit yield.",
        "causes": ["Fungal spores carried by wind", "Warm dry days with humid nights and shaded lower leaves"],
        "symptoms": ["White powdery dust-like spots on upper and lower leaf surfaces", "Leaves yellow, dry, and shrivel early"],
        "management": ["Remove the most heavily infected older leaves", "Improve airflow around vines", "Consult a local agricultural expert regarding safe approved options (e.g., horticultural oil or bio-fungicides) following label instructions"],
        "prevention": ["Plant resistant varieties in full sunlight", "Space vines properly", "Avoid overhead watering late in the day"],
    },
    "Strawberry___Leaf_scorch": {
        "crop": "Strawberry",
        "disease": "Leaf Scorch",
        "healthy": False,
        "summary": "A fungal disease causing dark purplish blotches that make leaves look burned or scorched.",
        "causes": ["Diplocarpon earliana fungus", "Frequent moisture, dense foliage, and rain splash", "Infected old leaves left in beds"],
        "symptoms": ["Irregular dark purple to red-brown blotches", "Leaves turn reddish-brown and curl at edges as if scorched", "Weakened plant vigor"],
        "management": ["Remove old and heavily scorched leaves after harvest", "Switch to drip or base watering", "Ask a local agricultural officer before applying any fungicide"],
        "prevention": ["Use disease-free planting stock", "Space plants well and apply clean mulch", "Keep beds well-drained"],
    },
    "Strawberry___healthy": {
        "crop": "Strawberry",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The strawberry leaf appears healthy.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Bright green leaves free from scorching or spots"],
        "management": ["Water at the base and keep mulch dry"],
        "prevention": ["Rotate beds and remove old dead foliage"],
    },
    "Tomato___Bacterial_spot": {
        "crop": "Tomato",
        "disease": "Bacterial Spot",
        "healthy": False,
        "summary": "A bacterial infection causing small dark greasy spots on tomato leaves and fruit.",
        "causes": ["Xanthomonas bacteria", "Warm rainy weather, splash irrigation, and handling wet plants", "Infected seeds or seedlings"],
        "symptoms": ["Small dark water-soaked spots that turn brown/black with yellow edges", "Spots merge and dry out leaves", "Small raised scabby spots on green fruit"],
        "management": ["Remove heavily spotted lower leaves safely", "Avoid touching plants when leaves are wet", "Check with a local agricultural specialist for approved copper or bio-control management; always follow label instructions"],
        "prevention": ["Use certified disease-free seeds/transplants", "Water at the root base and mulch soil to stop splash", "Rotate tomatoes away from chilli, brinjal, and potato for 2–3 years"],
    },
    "Tomato___Early_blight": {
        "crop": "Tomato",
        "disease": "Early Blight",
        "healthy": False,
        "summary": "A common fungal leaf-spot disease starting on older lower leaves during warm, humid weather.",
        "causes": ["Alternaria solani fungus", "Warm humid weather, morning dew, and rain splash", "Fungal spores surviving in old crop debris and soil"],
        "symptoms": ["Dark brown spots with concentric target-like rings", "Yellow halo around spots on lower older leaves", "Leaves gradually dry up and fall off"],
        "management": ["Prune and safely remove heavily infected lower leaves", "Improve airflow by staking/tying plants and removing weeds", "Ask a local agricultural extension expert about safe bio-fungicides (like neem-based or Trichoderma options) or registered fungicides; strictly follow label directions"],
        "prevention": ["Water at the base in the morning, never over leaves", "Apply organic mulch around stems to block soil splash", "Rotate tomatoes with non-solanaceous crops next season"],
    },
    "Tomato___Late_blight": {
        "crop": "Tomato",
        "disease": "Late Blight",
        "healthy": False,
        "summary": "A fast-moving disease that causes dark water-soaked leaf and fruit patches during cool, wet weather.",
        "causes": ["Phytophthora infestans pathogen", "Cool, cloudy, rainy, and highly humid conditions", "Airborne spores from infected nearby tomato or potato fields"],
        "symptoms": ["Large irregular gray-green to dark brown blotches", "White mold-like growth under leaves in humid mornings", "Rapid browning and collapse of stems and fruit"],
        "management": ["Act promptly and verify with your local agricultural officer or KVK", "Remove and destroy severely affected plants/leaves away from healthy rows", "Only use locally approved treatments following exact label safety instructions"],
        "prevention": ["Use resistant varieties and healthy seedlings", "Stake plants wide apart for fast drying", "Avoid evening overhead watering and keep nearby potato crops monitored"],
    },
    "Tomato___Leaf_Mold": {
        "crop": "Tomato",
        "disease": "Leaf Mold",
        "healthy": False,
        "summary": "A fungal disease common in humid conditions and polyhouses/greenhouses causing yellow patches above and velvety mold below.",
        "causes": ["Passalora fulva fungus", "High humidity (above 80–85%) and poor ventilation", "Prolonged leaf wetness"],
        "symptoms": ["Pale green to yellow patches on upper leaf surfaces", "Olive-green to brown velvety mold on the undersides", "Leaves curl, wither, and drop"],
        "management": ["Increase airflow/ventilation immediately, especially in greenhouses or dense beds", "Remove badly affected lower leaves safely", "Consult a local agricultural expert for safe registered options"],
        "prevention": ["Space plants adequately and prune lower suckers", "Water early in the morning at the base only", "Choose leaf-mold resistant hybrids"],
    },
    "Tomato___Septoria_leaf_spot": {
        "crop": "Tomato",
        "disease": "Septoria Leaf Spot",
        "healthy": False,
        "summary": "A fungal disease producing many small circular spots with gray centers and dark borders on older leaves.",
        "causes": ["Septoria lycopersici fungus", "Warm, wet weather and splashing rain/irrigation", "Infected weeds and old tomato debris"],
        "symptoms": ["Numerous small round spots with pale gray centers and dark brown rims", "Tiny black specks inside the spot centers", "Severe yellowing and early loss of lower leaves"],
        "management": ["Trim and discard lower infected leaves away from the field", "Avoid overhead watering and working in wet foliage", "Consult a local agricultural expert before applying any registered fungicide"],
        "prevention": ["Mulch around plants to block soil splash", "Rotate crops for at least 2 years", "Clean up plant residue at season end"],
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "crop": "Tomato",
        "disease": "Two-Spotted Spider Mite Damage",
        "healthy": False,
        "summary": "A pest infestation (not a fungus) where tiny mites suck plant sap, causing yellow stippling and fine webbing.",
        "causes": ["Tetranychus urticae mites", "Hot, dry, dusty weather", "Overuse of broad-spectrum sprays that kill natural predators"],
        "symptoms": ["Tiny yellow or white pin-prick speckles on leaves", "Bronzing or dried crispy leaves", "Fine silken webbing on undersides of leaves"],
        "management": ["Inspect undersides of leaves with a hand lens to confirm mites", "Rinse leaves gently with a strong water spray in the morning to dislodge mites", "Remove heavily infested leaves and consult a local expert for safe miticide or neem-based control following label directions"],
        "prevention": ["Reduce dust around borders and maintain even watering", "Encourage beneficial predatory insects", "Avoid unnecessary harsh pesticides"],
    },
    "Tomato___Target_Spot": {
        "crop": "Tomato",
        "disease": "Target Spot",
        "healthy": False,
        "summary": "A fungal disease causing small brown ringed spots on leaves, stems, and fruit.",
        "causes": ["Corynespora cassiicola fungus", "Warm, humid weather and frequent rainfall", "Poor canopy airflow"],
        "symptoms": ["Small brown-to-black lesions with concentric rings", "Spots on leaves, petioles, and sunken spots on fruit", "Leaf yellowing and drop in severe cases"],
        "management": ["Remove badly infected lower leaves", "Improve staking and airflow between rows", "Consult your local agricultural specialist for approved management options"],
        "prevention": ["Water at the soil base in the morning", "Remove old crop debris and rotate crops", "Keep weed growth controlled"],
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "crop": "Tomato",
        "disease": "Tomato Yellow Leaf Curl Virus (TYLCV)",
        "healthy": False,
        "summary": "A viral disease transmitted by whiteflies that stunts plants and curls young leaves upward.",
        "causes": ["Tomato Yellow Leaf Curl Virus", "Spread by tiny whitefly insects (Bemisia tabaci)"],
        "symptoms": ["Upward curling and cupping of young leaves", "Yellowing along leaf margins and between veins", "Stunted plant growth and flower/fruit drop"],
        "management": ["Viral diseases cannot be cured with fungicides; confirm with a local agricultural expert", "Carefully remove and destroy heavily infected young plants early to reduce virus spread", "Manage whiteflies using yellow sticky traps and extension-recommended safe options"],
        "prevention": ["Raise seedlings under insect-proof net", "Plant TYLCV-resistant tomato varieties", "Control weeds around field borders that host whiteflies"],
    },
    "Tomato___Tomato_mosaic_virus": {
        "crop": "Tomato",
        "disease": "Tomato Mosaic Virus (ToMV)",
        "healthy": False,
        "summary": "A contagious viral disease causing mottled light-and-dark green patterns and distorted leaves.",
        "causes": ["Tomato Mosaic Virus", "Spreads easily via hands, tools, contaminated seeds, and plant contact"],
        "symptoms": ["Light and dark green mosaic mottling on leaves", "Narrow, twisted, or fern-like young leaves", "Reduced fruit size and uneven ripening"],
        "management": ["No chemical spray cures this virus; isolate and carefully remove confirmed infected plants", "Wash hands with soap and disinfect pruning tools after handling plants", "Avoid using tobacco products near tomato seedlings"],
        "prevention": ["Use certified virus-free seeds and resistant hybrids", "Disinfect tools and seedling trays regularly", "Limit unnecessary handling of young plants"],
    },
    "Tomato___healthy": {
        "crop": "Tomato",
        "disease": "Healthy Leaf",
        "healthy": True,
        "summary": "The tomato leaf appears healthy with no visible disease spots or curling.",
        "causes": ["No disease detected in the image"],
        "symptoms": ["Even green leaf surface with normal shape and vigor"],
        "management": ["Continue morning watering at the base", "Scout lower leaves and undersides weekly"],
        "prevention": ["Stake plants and apply mulch", "Maintain balanced nutrition and good spacing"],
    },
}


def humanize_label(raw_label: str) -> Dict[str, Any]:
    """Return structured, human-readable details for any ML label."""
    if not raw_label:
        return {
            "raw_label": "",
            "crop": "Unknown Crop",
            "disease": "No Scan Yet",
            "display_name": "No Scan Yet",
            "healthy": False,
            "summary": "Upload a clear leaf photo to detect possible crop diseases.",
            "causes": [],
            "symptoms": [],
            "management": [],
            "prevention": [],
        }

    entry = DISEASE_INFO.get(raw_label)
    if entry:
        return {
            "raw_label": raw_label,
            "display_name": f"{entry['crop']} — {entry['disease']}",
            **entry,
        }

    # Graceful fallback for any custom retrained label format
    parts = raw_label.split("___", 1)
    crop = re.sub(r"[_,]+", " ", parts[0]).strip().title()
    disease = (
        re.sub(r"[_,]+", " ", parts[1]).strip()
        if len(parts) > 1
        else raw_label.replace("_", " ").strip()
    )
    healthy = "healthy" in disease.lower()
    return {
        "raw_label": raw_label,
        "crop": crop or "Crop",
        "disease": disease.title() if disease else "Unknown Condition",
        "display_name": f"{crop} — {disease.title()}" if crop else disease.title(),
        "healthy": healthy,
        "summary": (
            "The leaf appears healthy based on the image classifier."
            if healthy
            else "Possible plant stress or disease detected by the image model. Please verify with a local agricultural expert."
        ),
        "causes": ["No disease detected"] if healthy else ["Confirm exact cause in the field with a local agricultural officer."],
        "symptoms": ["Uniform healthy green appearance"] if healthy else ["Compare visible leaf spots, yellowing, or pests carefully."],
        "management": [
            "Continue routine monitoring and good crop hygiene.",
            "Consult a local agricultural expert before applying any treatment.",
        ],
        "prevention": [
            "Water at the base in the morning and ensure good airflow.",
            "Inspect leaves weekly and practice crop rotation.",
        ],
    }


def format_kb_context(raw_label: str, confidence: float | None = None) -> str:
    """Concise verified English context injected into the Ollama prompt."""
    info = humanize_label(raw_label)
    conf_str = f"{confidence:.1f}%" if confidence is not None else "unknown"
    uncertain = (confidence is not None and confidence < 60.0)
    lines = [
        f"ML model prediction (uncertain, NOT a confirmed diagnosis): {info['display_name']} (score: {conf_str})",
    ]
    if uncertain:
        lines.append(
            "CONFIDENCE WARNING: Score is below 60%. Strongly advise taking a clearer daylight close-up photo and verifying with a local agricultural expert."
        )
    lines.append(f"Verified summary: {info['summary']}")
    if info["causes"]:
        lines.append("Known causes: " + "; ".join(info["causes"]))
    if info["symptoms"]:
        lines.append("Key symptoms: " + "; ".join(info["symptoms"]))
    if info["management"]:
        lines.append("Safe management: " + "; ".join(info["management"]))
    if info["prevention"]:
        lines.append("Prevention: " + "; ".join(info["prevention"]))
    return "\n".join(lines)
