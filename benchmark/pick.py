import random
pool = ["Sony WH-1000XM5 headphones","Apple AirPods Pro 3","Nintendo Switch 2 console","Kindle Paperwhite 16GB","Ninja Creami NC301",
"Instant Pot Duo 6 quart","Logitech MX Master 3S","DeWalt DCD771C2 drill kit","Samsung T7 1TB SSD","Stanley Quencher 40 oz","LEGO Orchid 10311",
"Dyson V8 vacuum","Bose QuietComfort Ultra headphones","JBL Flip 6","GoPro Hero 13 Black","Garmin Forerunner 265","Keurig K-Mini","KitchenAid Artisan 5 quart mixer",
"Apple Watch SE","Xbox Series X","Meta Quest 3S 128GB","Anker 737 power bank","Vitamix E310","Theragun Mini","Sonos Era 100","Ray-Ban Wayfarer RB2140",
"Levi's 501 jeans","Hydro Flask 32 oz","Roku Streaming Stick 4K","Shark Navigator NV352"]
random.seed(20261224)
s = random.sample(pool, 12); print("\n".join(s))
