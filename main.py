import os
import discord
from discord import app_commands
from pymongo import MongoClient

# 1. Setup Database Connection using Render Environment Variables
MONGO_URI = os.environ.get('MONGO_URI')
db_client = MongoClient(MONGO_URI)
db = db_client['game_db']
players_collection = db['players']

# 2. Setup Discord Bot Client
class Bot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def on_ready(self):
        # Syncs the slash commands with Discord when the bot turns on
        await self.tree.sync()
        print(f'Logged in as {self.user} and commands synced!')

bot = Bot()

# 3. Create the /inventory Slash Command
@bot.tree.command(name="inventory", description="Check your in-game inventory")
async def inventory(interaction: discord.Interaction):
    discord_id = str(interaction.user.id)
    
    # Fetch player data from MongoDB
    player_data = players_collection.find_one({"discordId": discord_id})
    
    if not player_data:
        await interaction.response.send_message(
            "❌ Your account is not linked! Link it in-game first.", 
            ephemeral=True
        )
        return

    # Format the inventory list
    inventory_items = player_data.get("inventory", [])
    if not inventory_items:
        display_text = "Your inventory is currently empty!"
    else:
        display_text = ""
        for item in inventory_items:
            display_text += f"• **{item['name']}** x{item['quantity']}\n"

    # Create a clean visual Embed message
    embed = discord.Embed(
        title=f"🎒 {interaction.user.name}'s Inventory",
        description=display_text,
        color=discord.Color.blue()
    )
    
    await interaction.response.send_message(embed=embed)

# 4. Run the Bot using Render Environment Variable
BOT_TOKEN = os.environ.get('DISCORD_TOKEN')
bot.run(BOT_TOKEN)
  
