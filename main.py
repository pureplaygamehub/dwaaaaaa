import os
import discord
from discord.ext import commands
import random
import string
from keep_alive import keep_alive  # 👈 ADD THIS

TOKEN = os.getenv("TOKEN")  # 👈 Use Replit secret
VERIFY_ROLE_ID = 123456789012345678  # <-- YOUR ROLE ID

intents = discord.Intents.default()
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

verification_codes = {}

# ---------- MODALS ----------

class VerifyModal(discord.ui.Modal, title="Verification"):
    mc_username = discord.ui.TextInput(
        label="Minecraft Username",
        required=True
    )

    email = discord.ui.TextInput(
        label="Email Address",
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        code = "".join(random.choices(string.digits, k=6))
        verification_codes[interaction.user.id] = code

        # SEND CODE VIA YOUR BUSINESS SYSTEM HERE
        print(f"[DEBUG] Sent code {code} to {self.email.value}")

        await interaction.response.send_message(
            "✅ Code sent! Click below to enter it.",
            ephemeral=True,
            view=CodeInputView()
        )

# ---------- CODE CHECK ----------

class CodeModal(discord.ui.Modal, title="Enter Verification Code"):
    code = discord.ui.TextInput(label="Verification Code", required=True)

    async def on_submit(self, interaction: discord.Interaction):
        if verification_codes.get(interaction.user.id) != self.code.value:
            await interaction.response.send_message(
                "❌ Invalid code.",
                ephemeral=True
            )
            return

        role = interaction.guild.get_role(VERIFY_ROLE_ID)
        await interaction.user.add_roles(role)
        verification_codes.pop(interaction.user.id, None)

        await interaction.response.send_message(
            "🎉 You are now verified!",
            ephemeral=True
        )

# ---------- VIEWS ----------

class VerifyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Verify", style=discord.ButtonStyle.green)
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(VerifyModal())

class CodeInputView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)

    @discord.ui.button(label="Enter Code", style=discord.ButtonStyle.blurple)
    async def enter_code(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(CodeModal())

# ---------- COMMAND ----------

@bot.command()
@commands.has_permissions(administrator=True)
async def sendverify(ctx):
    await ctx.send(
        "Click below to verify:",
        view=VerifyView()
    )

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    bot.add_view(VerifyView())

# 👇 KEEP REPLIT ALIVE
keep_alive()

bot.run(TOKEN)
