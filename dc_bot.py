import os                                      #和作業系統互動(讀環境變數)
import discord                                 #dc主體
from discord.ext import commands               #dc做指令的部分
from dotenv import load_dotenv                 #讀env檔
import random                                  #隨機取數
import asyncio                                 #非同步工具
from datetime import datetime , timedelta      #取得日期時間
from typing import Literal                     #型別標註用
import sqlite3                                 #資料庫


#把env檔的token讀進來
load_dotenv()
token=os.getenv('DISCORD_BOT_TOKEN')
intents=discord.Intents.default()
#指令預設 !
intents.message_content = True
bot =commands.Bot(command_prefix="!",intents=intents)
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
async def date(ctx):
    '''現在時刻'''
    a=datetime.now()
    await ctx.send(f'現在是 {a.strftime('%m/%d')} 的 {a.strftime('%H')} 點 {a.strftime('%M')} 分')

@bot.hybrid_command()
async def mathe(ctx,a:float,b:float,c: Literal['+','-','x','➗','整除','取餘數','平方']):
    """兩數做運算，a,b為數字c為運算符號"""
    if c=='+': total=a+b
    elif c=='-':total=a-b
    elif c=='x':total=a*b
    elif c=='平方': total=a**b
    else:
        if b==0: 
            await ctx.send('除數b不可以是0')
            return
        else:
            if c=='➗': total=a/b
            elif c=='整除': total=a//b
            else: total=a%b
    total=round(total,10)
    if total==520: await ctx.send("我愛你")
    elif total.is_integer(): await ctx.send(f'{int(total)}')
    else : await ctx.send(f"{total}")

@bot.hybrid_command()
async def play_game(ctx,a:Literal['猜數字','幾A幾B']):
    """和電腦玩遊戲"""
    counts=0
    def check(m):
        return m.author==ctx.author and m.channel==ctx.channel
    if a=='猜數字':
        x=random.randint(1,100)
        await ctx.send(f"{ctx.author.mention}我已經想好數字了.ᐟ 請輸入 1 ~ 100")
        while True:
            try:
                msg=await bot.wait_for("message",check=check,timeout=30)
                n=int(msg.content)
                if n<1 or n>100:
                    raise ValueError("數值超過")
        
            except asyncio.TimeoutError :
                await ctx.send("剩下10秒")
                try:
                    await bot.wait_for("message",timeout=10)
                except asyncio.TimeoutError:
                    await ctx.send("太久未回覆，遊戲結束")
                    return
                continue
            except ValueError as e:
                if str(e)=="數值超過":
                    await ctx.send(f"{ctx.author.mention}請給輸入1～100的數字")
                else:await ctx.send(f"{ctx.author.mention}請輸入數字")
                continue
            counts+=1
            if n==x:
                await ctx.send(f"{ctx.author.mention}恭喜你猜對，共猜了{counts}次")
                return
            else: 
                if abs(n-x)<=5:
                    await ctx.send(f"{ctx.author.mention}差一點點了，加油٩(˃̶͈̀௰˂̶͈́)و")
                    await ctx.send(f"{ctx.author.mention}小提示：||兩數相減小於{abs(n-x)}||")
                elif n>x:
                    await ctx.send(f"{ctx.author.mention}太大了")
                else: await ctx.send(f"{ctx.author.mention}太小了")
                continue
    elif a=='幾A幾B':
        a="".join(map(str,random.sample(range(10),4))) #取4個不連續的數
        await ctx.send(f"{ctx.author.mention}我已經想好了，來吧.ᐟ（輸入q是放棄）")
        while True:
            try:
                msg=await bot.wait_for("message",check=check,timeout=60)
            except asyncio.TimeoutError:
                await ctx.send(f'{ctx.author.mention}剩下10秒')
                try:
                    await bot.wait_for ('message',check=check,timeout=10)
                except asyncio.TimeoutError:
                    await ctx.send (f'{ctx.author.mention}太久未回覆，結束遊戲！答案是{a}')
                    return
                continue
            n=msg.content.strip()
            if n.lower()=="q": await ctx.send(f'{ctx.author.mention}放棄遊戲，答案是{a}') ; break
            if len(set(n))!=4 or not n.isdigit() or len(n)!=4 :
                await ctx.send(f"{ctx.author.mention}數值錯誤，請重新輸入")
                continue
            A,B=0,0
            counts+=1
            for i in range(4):
                if n[i]==a[i]:
                    A+=1
                elif n[i] in a:
                    B+=1
            if A==4:
                await ctx.send(f"{ctx.author.mention}恭喜答對.ᐟ 共用了{counts}次")
                break
            elif A==B==0:
                await ctx.send(f'{ctx.author.mention}都沒有')
            else: await ctx.send(f'{A}A{B}B')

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

studying={}
#打開(沒有就建立)'study.db'，並確保裡面有study_log的表
db=sqlite3.connect('study.db')
cur=db.cursor()
cur.execute('create table if not exists study_log (user_id integer, seconds integer, ts text)')
db.commit()
#存檔 (datetime.now().isoformat 將現在時間轉成文字)
def save_log(user_id,seconds):
    cur.execute('insert into study_log values(?,?,?)',
                (user_id,seconds,datetime.now().isoformat()))
    db.commit()

#channel 讓dc指令晚點發, ephemeral 看dc回傳的指令是不是只有你能看到
async def voice_stop(ctx):
    '''回傳TRUE=使用者在語音頻道，false=放棄'''
    if ctx.author.voice is not None: return True
    await ctx.channel.send(f'{ctx.author.mention} 請在10秒內回到通話中')
    sec=0
    while sec<10:
        sec+=1
        await asyncio.sleep(1)
        if ctx.author.voice : return True
    await ctx.channel.send(f'{ctx.author.mention} 已為你取消排程')
    return False

#divmod()是取商,餘數
@bot.hybrid_command()
async def search(ctx,a:Literal['今天','這週','全部']):
    '''查看專注時間'''
    if a=='今天':
        day=datetime.now().strftime('%Y-%m-%d')
    elif a=='這週':
        day=(datetime.now()-timedelta(days=6)).strftime('%Y-%m-%d')
    else:
        day=''
    cur.execute('select sum(seconds) from study_log where user_id=? and ts>=?',(ctx.author.id,day))
    total=cur.fetchone()[0] or 0
    h,rest=divmod(total,60**2)
    m,s=divmod(rest,60)
    await ctx.send(f'你讀了{h} 小時 {m} 分鐘 {s} 秒')

#enumerate ()是讓每一項項目從第幾編號開始計算
@bot.hybrid_command()
async def rank(ctx,r:Literal['全服','本伺服器']):
    '''專注時間排行榜'''
    await ctx.defer()#延後傳送指令
    cur.execute('select user_id, sum(seconds) from study_log group by user_id order by sum(seconds) desc limit 10')
    rows=cur.fetchall()
    lines=[]
    me=[]
    for i,(uid,sec) in enumerate(rows,1):
        try :
            if r=='本伺服器':
                user=await ctx.guild.fetch_member(uid)
            else:
                user= await bot.fetch_user(uid)
        except discord.NotFound:
            continue
        day,times= divmod(sec,24*60*60)
        h,our=divmod(times,60**2)
        m=our//60
        if i<6:
            lines.append(f'第 {i} 名是 {user.display_name}，總時數：{day}天{h}小時{m}分鐘')
        if ctx.author.id==uid:
            me.append(f'你在第 {i} 名，總時間為 {day} 天 {h} 小時 {m} 分鐘')
    if not lines:
        await ctx.send('還沒有任何紀錄')
        return
    msg='\n'.join(lines)
    if  me:
        msg+='\n'+''.join(me)
    await ctx.send(msg)

@bot.hybrid_command()
async def finish(ctx):
    '''結束計時'''
    if not studying.get(ctx.author.id,False):
        await tell(ctx,'你沒有在計時',ephemeral=True)
        return
    else:
        studying[ctx.author.id]=False
        #/指令因為3秒內要回應，所以當今天用/的時候就發出去，ephemeral 暫時的，只有打指令的人看的到
        if ctx.interaction:
        #     await ctx.send(f"{ctx.author.mention} 結束計時", ephemeral =True)
        #defer 等一下再回覆 delete_original_response()把那個位置刪掉，不會傳送東西出去
            await ctx.defer(ephemeral =True)
            await ctx.interaction.delete_original_response()

async def tell(ctx,x):
    if ctx.interaction:
        await ctx.send(x,ephemeral=True)
    else: 
        await ctx.send(x,delete_after=10)

@bot.hybrid_command()
async def study(ctx, time_hr:int=0, time_min :int=0 ,time_sec:int=0):
    '''專注計時器'''
    if studying.get(ctx.author.id,False):
        await tell(ctx,'已經在計時，結束時請用 finish 指令')
        return
    min=time_min*60
    hr=time_hr*60*60
    s=min+hr+time_sec
    if s==0:
        studying[ctx.author.id]=True
        start=datetime.now()
        unfocus=0
        await tell(ctx,'開始計時，結束時請用 finish 指令')
        while studying[ctx.author.id]==True:
            await asyncio.sleep(1)
            if ctx.author.voice is None:
                unfocus+=1
        nows=datetime.now()
        focus=round((nows-start).total_seconds())-unfocus
        await ctx.channel.send(f'你從{start.strftime('%m/%d %H:%M')}讀到{nows.strftime('%m/%d %H:%M')}，中間休息了{int(unfocus)}秒')
    else:
        await tell(ctx,f'開始專注{time_hr}小時{time_min}分鐘{time_sec}秒')
        focus=0
        studying[ctx.author.id]=True
        while focus<s and studying[ctx.author.id]:
            await asyncio.sleep(1)
            if ctx.author.voice is None:
                if not await voice_stop(ctx): break
            else: focus+=1
        if s==focus:
            await ctx.channel.send(f'{ctx.author.mention} 時間到!!!!')
        else: 
            hr=focus//(60**2)
            minn=(focus%(60**2))//60
            sec=(focus%(60**2))%60
            await ctx.channel.send(f'{ctx.author.mention} 提前把時間結束，這次專注了{int(hr)}小時{int(minn)}分鐘{int(sec)}秒')
        studying[ctx.author.id]=False
    if focus>0:
        save_log(ctx.author.id,focus)

bot.run(token)
