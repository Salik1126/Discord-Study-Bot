import os 
import discord 
from discord.ext import commands
from dotenv import load_dotenv
import random
import asyncio
from datetime import datetime
studying={}
#把env檔的token讀進來
load_dotenv()
token=os.getenv('DISCORD_BOT_TOKEN')
intents=discord.Intents.default()

intents.message_content = True
bot =commands.Bot(command_prefix="!",intents=intents)
#指令如果不是'/'的時候要先呼叫總管才有辦法變成/
@bot.command()
@commands.has_permissions(administrator= True)
async def synccommands(ctx):
    await bot.tree.sync()
    await ctx.send("同步完成")
#指令如果不是'/'的時候要先呼叫總管才有辦法變成/
@bot.command()
@commands.has_permissions(administrator= True)
async def synccommands(ctx):
    await bot.tree.sync()
    await ctx.send("同步完成")
#其他function
@bot.hybrid_command()
async def ping(ctx): 
    '''測試機器人是否在線'''
    await ctx.send("pong")

@bot.hybrid_command()
async def add(ctx, a:float,b:float):
    '''兩數加法''' 
    await ctx.send(a+b)

class PlayView(discord.ui.View):
    def get_content(self,user):
        counter={1:'剪刀',2:'石頭',3:'布'}
        com=random.randint(1,3)
        text= f'你出了{counter[user]}，對手出了{counter[com]}'
        if com+1==user or (com==3 and user==1): 
            return text+' 你贏了'
        elif com==user: 
            return text+' 你平手'
        else: 
            return text+' 你輸了'
        

    @discord.ui.button(label='剪刀',style=discord.ButtonStyle.green,emoji="✌🏻")
    #self是PlayView物件本身 interaction 這次按鈕事件
    async def scissors(self,interaction: discord.Interaction,button:discord.ui.Button):
        user=1
        #await表示他完成後再繼續 
        await interaction.response.edit_message(content=self.get_content(user))

    @discord.ui.button(label='石頭',style=discord.ButtonStyle.green,emoji="✊🏻")
    async def rock(self,interaction: discord.Interaction,button:discord.ui.Button):
        user=2
        await interaction.response.edit_message(content=self.get_content(user))

    @discord.ui.button(label='布',style=discord.ButtonStyle.green,emoji="🖐🏻")
    async def peper(self,interaction: discord.Interaction,button:discord.ui.Button):
        user=3
        await interaction.response.edit_message(content=self.get_content(user))

    @discord.ui.button(label='不玩了',style=discord.ButtonStyle.red)
    async def stop(self,interaction: discord.Interaction,button:discord.ui.Button):
        await interaction.response.edit_message(content='你非常沒有風度地停止了遊戲', view=None)
@bot.hybrid_command()
async def play(ctx):
    '''剪刀石頭布'''
    await ctx.send("選擇你要出什麼",view=PlayView())


async def voice_stop(ctx):
    '''回傳TRUE=使用者在語音頻道，false=放棄'''
    if ctx.author.voice is not None: return True
    await ctx.send(f'{ctx.author.mention} 請在10秒內回到通話中')
    sec=0
    while sec<10:
        sec+=1
        await asyncio.sleep(1)
        if ctx.author.voice : return True
    await ctx.send(f'{ctx.author.mention} 已為你取消排程')
    return False
    

@bot.hybrid_command()
async def finish(ctx):
    '''結束計時'''
    studying[ctx.author.id]=False
    await ctx.send(f"{ctx.author.mention} 結束計時")

@bot.hybrid_command()
async def study(ctx, time_hr:int=0, time_min :int=0 ,time_sec:int=0):
    '''讀書計時器'''
    min=time_min*60
    hr=time_hr*60*60
    s=min+hr+time_sec
    if s==0:
        studying[ctx.author.id]=True
        start=datetime.now()
        unfocus=0
        await ctx.send(f'{ctx.author.mention} 開始計時，結束時請輸入 !finish ')
        while studying[ctx.author.id]==True:
            await asyncio.sleep(1)
            if ctx.author.voice is None:
                unfocus+=1
        nows=datetime.now()
        await ctx.send(f'你從{start.strftime('%m/%d %H:%M')}讀到{nows.strftime('%m/%d %H:%M')}，中間休息了{int(unfocus)}秒')
    else:
        await ctx.send(f"{ctx.author.mention} 開始專注{time_hr}小時{time_min}分鐘{time_sec}秒")
        focus=0
        studying[ctx.author.id]=True
        while focus<s and studying[ctx.author.id]:
            await asyncio.sleep(1)
            if ctx.author.voice is None:
                if not await voice_stop(ctx): break
            else: focus+=1
        if s==focus:
            await ctx.send(f'{ctx.author.mention} 時間到!!!!')
        else: 
            hr=focus//(60**2)
            minn=(focus%(60**2))//60
            sec=(focus%(60**2))%60
            await ctx.send(f'{ctx.author.mention} 提前把時間結束，這次專注了{int(hr)}小時{int(minn)}分鐘{int(sec)}秒')
        studying[ctx.author.id]=False

bot.run(token)
