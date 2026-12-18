//+------------------------------------------------------------------+
//| HaikuTrader EA v0.17 - DEMO ONLY                                 |
//| Claude Haiku decides BUY/SELL/HOLD/CLOSE (via haiku_bridge.py).  |
//| This EA owns every risk rule; the model cannot override them.    |
//+------------------------------------------------------------------+
#property version   "0.17"
#property strict
#include <Trade/Trade.mqh>

enum ENUM_LOTMODE { LOT_FIXED=0, LOT_RISK=1 };
enum ENUM_TFMODE  { TF_SINGLE=0, TF_MTF=1 };

input ENUM_TFMODE     InpTFMode        = TF_MTF;      // TF mode (single / multi-TF)
input ENUM_TIMEFRAMES InpEntryTF       = PERIOD_M15;  // Decision timeframe
input ENUM_TIMEFRAMES InpFilterTF      = PERIOD_H1;   // Context timeframe (multi-TF)
input ENUM_LOTMODE    InpLotMode       = LOT_RISK;    // Lot mode (fixed / risk % = compounding)
input double          InpFixedLot      = 0.10;        // Fixed lot (fixed mode)
input double          InpRiskPct       = 1.0;         // Risk % of equity per trade (risk mode)
input double          InpMaxRiskPct    = 1.5;         // Max risk per trade, % of equity
input double          InpMaxRiskUSD    = 0;           // Max risk per trade, USD (0 = off)
input double          InpDailyLossPct  = 3.0;         // Daily loss stop, % of day-start balance
input double          InpWeeklyLossPct = 7.0;         // Weekly loss stop, % of week-start balance
input double          InpMaxDDPct      = 15.0;        // Permanent stop: drawdown % from equity peak (0 = off)
input double          InpSLAtrMin      = 0.5;         // Stop loss min, x ATR14
input double          InpSLAtrMax      = 2.0;         // Stop loss max, x ATR14
input double          InpBER           = 1.0;         // Move SL to break-even+ after profit, x initial risk (R)
input double          InpMinRR         = 1.5;         // Min take-profit, x stop distance (TP 0 = none)
input double          InpMaxSpreadPctSL= 20.0;        // Max spread, % of SL distance
input bool            InpNewsFilter    = true;        // High-impact news filter
input int             InpNewsBeforeMin = 30;         // News: minutes before
input int             InpNewsAfterMin  = 15;         // News: minutes after
input int             InpFridayStopHour  = 20;        // Friday: no new trades from hour (server)
input int             InpFridayCloseHour = 22;        // Friday: close position at hour (server)
input int             InpNoOpenFromMin   = 1380;      // Daily: no new trades from minute (1380 = 23:00)
input int             InpNoOpenUntilMin  = 90;        // Daily: ... until minute (90 = 01:30)
input int             InpDayCloseMin     = 1420;      // Daily: close position at minute (1420 = 23:40, 0 = off)
input string          InpEarlyCloseDates = "2026.12.24,2026.12.31"; // Early-close dates (server date, comma separated)
input int             InpEarlyCloseMin   = 1200;      // Early-close time, server minute (1200 = 20:00)
input int             InpMaxAnswerSec  = 180;         // Ignore AI answers older than (sec)
input int             InpBars          = 40;          // Bars sent to the AI
input long            InpMagic         = 20261217;    // Magic number

CTrade   trade;
int      hAtr=INVALID_HANDLE, hF=INVALID_HANDLE, hS=INVALID_HANDLE, hRsi=INVALID_HANDLE;
datetime gLastBar=0;
string   gPending="";      // id waiting for an answer
double   gPendingAtr=0;
string   gStatus="starting";
string   DIR="HaikuTrader\\";

string Key(const string s) { return "HT."+(string)AccountInfoInteger(ACCOUNT_LOGIN)+"."+_Symbol+"."+(string)InpMagic+"."+s; }
string StateFile()    { return DIR+_Symbol+"_state.json"; }
string DecisionFile() { return DIR+_Symbol+"_decision.txt"; }

int OnInit()
{
   if(AccountInfoInteger(ACCOUNT_TRADE_MODE)!=ACCOUNT_TRADE_MODE_DEMO)
   { Alert("HaikuTrader: DEMO accounts only. EA stopped."); return INIT_FAILED; }
   if(InpSLAtrMin<=0 || InpSLAtrMax<InpSLAtrMin || InpBars<10) return INIT_PARAMETERS_INCORRECT;
   hAtr=iATR(_Symbol,InpEntryTF,14);
   hF=iMA(_Symbol,InpEntryTF,20,0,MODE_EMA,PRICE_CLOSE);
   hS=iMA(_Symbol,InpEntryTF,50,0,MODE_EMA,PRICE_CLOSE);
   hRsi=iRSI(_Symbol,InpEntryTF,14,PRICE_CLOSE);
   if(hAtr==INVALID_HANDLE||hF==INVALID_HANDLE||hS==INVALID_HANDLE||hRsi==INVALID_HANDLE) return INIT_FAILED;
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetTypeFillingBySymbol(_Symbol);
   trade.SetDeviationInPoints(30);
   FolderCreate("HaikuTrader",FILE_COMMON);
   EventSetTimer(2);
   return INIT_SUCCEEDED;
}
void OnDeinit(const int reason) { EventKillTimer(); Comment(""); }
void OnTick() { Manage(); }

//--- position of this EA on this symbol
ulong MyPosition()
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong t=PositionGetTicket(i);
      if(t>0 && PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic) return t;
   }
   return 0;
}

//--- realised P/L of this EA since 'from' (includes manual closes of its positions)
double RealisedSince(datetime from)
{
   if(!HistorySelect(from-30*86400,TimeTradeServer()+60)) return -DBL_MAX; // fail closed
   long ids[]; int n=0, total=HistoryDealsTotal();
   for(int i=0;i<total;i++)
   {
      ulong d=HistoryDealGetTicket(i);
      if(HistoryDealGetString(d,DEAL_SYMBOL)!=_Symbol || HistoryDealGetInteger(d,DEAL_MAGIC)!=InpMagic) continue;
      ArrayResize(ids,n+1); ids[n++]=HistoryDealGetInteger(d,DEAL_POSITION_ID);
   }
   double sum=0;
   for(int i=0;i<total;i++)
   {
      ulong d=HistoryDealGetTicket(i);
      if((datetime)HistoryDealGetInteger(d,DEAL_TIME)<from) continue;
      long id=HistoryDealGetInteger(d,DEAL_POSITION_ID);
      for(int k=0;k<n;k++) if(ids[k]==id)
      { sum+=HistoryDealGetDouble(d,DEAL_PROFIT)+HistoryDealGetDouble(d,DEAL_SWAP)+HistoryDealGetDouble(d,DEAL_COMMISSION); break; }
   }
   return sum;
}
datetime DayStart()  { datetime t=TimeTradeServer(); return t-(t%86400); }
datetime WeekStart() { MqlDateTime s; TimeToStruct(DayStart(),s); return DayStart()-((s.day_of_week+6)%7)*86400; }

bool NewsNear(string &why)
{
   static datetime at=0; static bool hit=false; static string msg="";
   datetime t=TimeLocal();
   if(t-at>=30 || at==0) { msg=""; hit=NewsLookup(msg); at=t; }
   if(hit) why=msg;
   return hit;
}

bool NewsLookup(string &why)
{
   if(!InpNewsFilter) return false;
   string cur[2];
   cur[0]=SymbolInfoString(_Symbol,SYMBOL_CURRENCY_PROFIT);
   cur[1]=SymbolInfoString(_Symbol,SYMBOL_CURRENCY_BASE);
   datetime now=TimeTradeServer();
   for(int c=0;c<2;c++)
   {
      if(StringLen(cur[c])!=3 || cur[c]=="XAU" || cur[c]=="GOL" || (c==1 && cur[1]==cur[0])) continue;
      MqlCalendarValue v[];
      ResetLastError();
      CalendarValueHistory(v,now-InpNewsAfterMin*60,now+InpNewsBeforeMin*60,NULL,cur[c]);
      if(ArraySize(v)==0 && GetLastError()!=0) { why="calendar unavailable"; return true; }
      for(int i=0;i<ArraySize(v);i++)
      {
         MqlCalendarEvent e;
         if(CalendarEventById(v[i].event_id,e) && e.importance==CALENDAR_IMPORTANCE_HIGH)
         { why="news "+cur[c]+" "+e.name; return true; }
      }
   }
   return false;
}

bool EarlyCloseToday()
{
   if(InpEarlyCloseDates=="") return false;
   string d=TimeToString(TimeTradeServer(),TIME_DATE);
   return StringFind(","+InpEarlyCloseDates+",",","+d+",")>=0;
}
int MinOfDay() { MqlDateTime s; TimeToStruct(TimeTradeServer(),s); return s.hour*60+s.min; }
bool FridayAfter(int hour) { MqlDateTime s; TimeToStruct(TimeTradeServer(),s); return s.day_of_week==5 && s.hour>=hour; }

//--- balance at the start of the period, remembered across restarts
double PeriodBase(const string name,datetime start)
{
   string k=Key(name+"."+(string)(long)start);
   if(!GlobalVariableCheck(k)) GlobalVariableSet(k,AccountInfoDouble(ACCOUNT_BALANCE)-MathMin(0,RealisedSince(start)));
   return GlobalVariableGet(k);
}

double RiskCap()
{
   double cap=AccountInfoDouble(ACCOUNT_EQUITY)*InpMaxRiskPct/100.0;
   if(InpMaxRiskUSD>0) cap=MathMin(cap,InpMaxRiskUSD);
   return cap;
}

bool CanOpen(string &why)
{
   double eq=AccountInfoDouble(ACCOUNT_EQUITY);
   string pk=Key("peak");
   if(!GlobalVariableCheck(pk) || eq>GlobalVariableGet(pk)) GlobalVariableSet(pk,eq);
   if(InpMaxDDPct>0 && eq<GlobalVariableGet(pk)*(1.0-InpMaxDDPct/100.0)) GlobalVariableSet(Key("halt"),1);
   if(GlobalVariableCheck(Key("halt"))) { why="PERMANENT STOP: drawdown limit hit (delete global "+Key("halt")+" to reset)"; return false; }
   if(!TerminalInfoInteger(TERMINAL_TRADE_ALLOWED) || !MQLInfoInteger(MQL_TRADE_ALLOWED)) { why="Algo Trading is off"; return false; }
   if(RealisedSince(DayStart())<=-PeriodBase("day",DayStart())*InpDailyLossPct/100.0)    { why="daily loss limit"; return false; }
   if(RealisedSince(WeekStart())<=-PeriodBase("week",WeekStart())*InpWeeklyLossPct/100.0) { why="weekly loss limit"; return false; }
   if(FridayAfter(InpFridayStopHour)) { why="Friday cut-off"; return false; }
   int m=MinOfDay();
   if(m>=InpNoOpenFromMin || m<InpNoOpenUntilMin) { why="daily rollover window"; return false; }
   if(EarlyCloseToday() && m>=InpEarlyCloseMin-90) { why="holiday early close"; return false; }
   if(NewsNear(why)) return false;
   why="ok";
   return true;
}

void CloseMine(const string why)
{
   ulong t=MyPosition();
   if(t==0) { GlobalVariableDel(Key("close")); return; }
   GlobalVariableSet(Key("close"),1);       // retried until the position is gone
   if(trade.PositionClose(t)) Print("HaikuTrader close: ",why);
}

//--- protective rules, run on every tick and timer
void Manage()
{
   ulong t=MyPosition();
   if(t==0) { GlobalVariableDel(Key("close")); return; }
   string why="";
   if(GlobalVariableCheck(Key("close"))) { CloseMine("retry"); return; }
   if(FridayAfter(InpFridayCloseHour)) { CloseMine("Friday close"); return; }
   if(InpDayCloseMin>0 && MinOfDay()>=InpDayCloseMin) { CloseMine("daily close"); return; }
   if(EarlyCloseToday() && MinOfDay()>=InpEarlyCloseMin-20) { CloseMine("holiday early close"); return; }
   if(NewsNear(why) && why!="calendar unavailable") { CloseMine(why); return; }

   long   type=PositionGetInteger(POSITION_TYPE);
   double open=PositionGetDouble(POSITION_PRICE_OPEN), sl=PositionGetDouble(POSITION_SL), tp=PositionGetDouble(POSITION_TP);
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID), ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK);
   string pid=(string)PositionGetInteger(POSITION_IDENTIFIER);
   double fav=(type==POSITION_TYPE_BUY)?bid-open:open-ask;            // in price units, closing side
   string mk=Key("mfe."+pid), nk=Key("mae."+pid);
   if(!GlobalVariableCheck(mk) || fav>GlobalVariableGet(mk)) GlobalVariableSet(mk,fav);
   if(!GlobalVariableCheck(nk) || fav<GlobalVariableGet(nk)) GlobalVariableSet(nk,fav);
   if((type==POSITION_TYPE_BUY && sl>=open) || (type==POSITION_TYPE_SELL && sl>0 && sl<=open)) GlobalVariableSet(Key("be."+pid),1);
   string ak=Key("atr."+(string)PositionGetInteger(POSITION_IDENTIFIER));
   if(sl==0) { CloseMine("position without SL"); return; }
   string dk=Key("dist."+(string)PositionGetInteger(POSITION_IDENTIFIER));
   if(InpBER<=0 || (!GlobalVariableCheck(dk) && !GlobalVariableCheck(ak))) return;
   double r=GlobalVariableCheck(dk)?GlobalVariableGet(dk):GlobalVariableGet(ak);   // ATR fallback for v0.14 positions
   double pad=(ask-bid)+10*_Point;
   if(type==POSITION_TYPE_BUY && bid-open>=InpBER*r && sl<open)
      trade.PositionModify(t,NormalizeDouble(open+pad,_Digits),tp);
   if(type==POSITION_TYPE_SELL && open-ask>=InpBER*r && sl>open)
      trade.PositionModify(t,NormalizeDouble(open-pad,_Digits),tp);
}

string Bars(ENUM_TIMEFRAMES tf,int count)
{
   MqlRates r[];
   int n=CopyRates(_Symbol,tf,1,count,r);   // closed bars only
   string s="";
   for(int i=0;i<n;i++)
      s+=(i?",":"")+StringFormat("[\"%s\",%s,%s,%s,%s,%I64d]",TimeToString(r[i].time,TIME_DATE|TIME_MINUTES),
         DoubleToString(r[i].open,_Digits),DoubleToString(r[i].high,_Digits),
         DoubleToString(r[i].low,_Digits),DoubleToString(r[i].close,_Digits),r[i].tick_volume);
   return "["+s+"]";
}
double Buf(int h) { double b[1]; if(CopyBuffer(h,0,1,1,b)!=1) return 0; return b[0]; }

double MaxSLAtr(double atr)
{
   double lot=(InpLotMode==LOT_FIXED)?InpFixedLot:SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN);
   double ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK), loss=0;
   if(!OrderCalcProfit(ORDER_TYPE_BUY,_Symbol,lot,ask,ask-atr,loss) || loss>=0) return 0;
   double cap=RiskCap();
   if(InpLotMode==LOT_RISK) cap=MathMin(cap,AccountInfoDouble(ACCOUNT_EQUITY)*InpRiskPct/100.0);  // else min lot exceeds the risk budget
   return MathMin(InpSLAtrMax,MathFloor(cap/(-loss)*100.0)/100.0);   // round down
}

bool WriteState(datetime bar,bool canOpen,const string why)
{
   double atr=Buf(hAtr); if(atr<=0) return false;
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID), ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK);
   string id=(string)(long)bar;
   double kmax=MaxSLAtr(atr);
   if(kmax<InpSLAtrMin) { canOpen=false; kmax=InpSLAtrMin; }   // too volatile for this account
   string pos="null";
   if(MyPosition()>0)
      pos=StringFormat("{\"side\":\"%s\",\"entry\":%s,\"sl\":%s,\"tp\":%s,\"profit_usd\":%.2f,\"minutes_open\":%d}",
          PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY?"BUY":"SELL",
          DoubleToString(PositionGetDouble(POSITION_PRICE_OPEN),_Digits),DoubleToString(PositionGetDouble(POSITION_SL),_Digits),
          DoubleToString(PositionGetDouble(POSITION_TP),_Digits),PositionGetDouble(POSITION_PROFIT),
          (int)((TimeTradeServer()-(datetime)PositionGetInteger(POSITION_TIME))/60));
   string j=StringFormat("{\"id\":\"%s\",\"symbol\":\"%s\",\"entry_tf\":\"%s\",\"server_time\":\"%s\",\"bid\":%s,\"ask\":%s,",
      id,_Symbol,EnumToString(InpEntryTF),TimeToString(TimeTradeServer(),TIME_DATE|TIME_MINUTES),
      DoubleToString(bid,_Digits),DoubleToString(ask,_Digits));
   j+=StringFormat("\"atr14\":%s,\"ema20\":%s,\"ema50\":%s,\"rsi14\":%.1f,",
      DoubleToString(atr,_Digits),DoubleToString(Buf(hF),_Digits),DoubleToString(Buf(hS),_Digits),Buf(hRsi));
   j+=StringFormat("\"can_open\":%s,\"sl_atr_min\":%.2f,\"sl_atr_max\":%.2f,\"position\":%s,",canOpen?"true":"false",InpSLAtrMin,kmax,pos);
   j+="\"bars_entry\":"+Bars(InpEntryTF,InpBars);
   if(InpTFMode==TF_MTF) j+=",\"filter_tf\":\""+EnumToString(InpFilterTF)+"\",\"bars_filter\":"+Bars(InpFilterTF,InpBars/2);
   j+="}";
   string tmp=StateFile()+".tmp";
   int f=FileOpen(tmp,FILE_WRITE|FILE_TXT|FILE_ANSI|FILE_COMMON,0,CP_UTF8);
   if(f==INVALID_HANDLE) return false;
   FileWriteString(f,j); FileClose(f);
   if(!FileMove(tmp,FILE_COMMON,StateFile(),FILE_COMMON|FILE_REWRITE)) return false;
   gPending=id; gPendingAtr=atr;
   return true;
}

void LogRow(const string id,const string action,double k,double tpk,const string result,const string reason)
{
   int f=FileOpen(DIR+_Symbol+"_decisions_v2.csv",FILE_READ|FILE_WRITE|FILE_TXT|FILE_ANSI|FILE_COMMON|FILE_SHARE_READ,0,CP_UTF8);
   if(f==INVALID_HANDLE) return;
   if(FileSize(f)==0) FileWriteString(f,"server_time,id,action,sl_atr,tp_atr,bid,ask,spread,atr14,result,reason\n");
   FileSeek(f,0,SEEK_END);
   double b=SymbolInfoDouble(_Symbol,SYMBOL_BID), a=SymbolInfoDouble(_Symbol,SYMBOL_ASK);
   FileWriteString(f,StringFormat("%s,%s,%s,%.2f,%.2f,%s,%s,%s,%s,\"%s\",\"%s\"\n",TimeToString(TimeTradeServer()),id,action,k,tpk,
      DoubleToString(b,_Digits),DoubleToString(a,_Digits),DoubleToString(a-b,_Digits),DoubleToString(gPendingAtr,_Digits),result,reason));
   FileClose(f);
}

string Open(bool buy,double k,double tpk)
{
   string why="";
   if(!CanOpen(why)) return "skip: "+why;
   if(MyPosition()>0) return "skip: position already open";
   k=MathMax(InpSLAtrMin,MathMin(InpSLAtrMax,k));
   double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID), ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK);
   double price=buy?ask:bid, dist=k*gPendingAtr;
   double minDist=SymbolInfoInteger(_Symbol,SYMBOL_TRADE_STOPS_LEVEL)*_Point+(ask-bid);
   if(dist<minDist) return "skip: SL inside stops level";
   if((ask-bid)>dist*InpMaxSpreadPctSL/100.0) return "skip: spread too wide";
   double sl=NormalizeDouble(buy?price-dist:price+dist,_Digits);
   if(tpk>0 && InpMinRR>0 && tpk<InpMinRR*k) tpk=InpMinRR*k;   // keep reward above risk
   double tp=(tpk>0)?NormalizeDouble(buy?price+tpk*gPendingAtr:price-tpk*gPendingAtr,_Digits):0;
   if(tp!=0 && tpk*gPendingAtr<minDist+(ask-bid)) tp=0;
   ENUM_ORDER_TYPE type=buy?ORDER_TYPE_BUY:ORDER_TYPE_SELL;

   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP), vmin=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN);
   double lot=InpFixedLot, loss1=0;
   if(InpLotMode==LOT_RISK)
   {
      if(!OrderCalcProfit(type,_Symbol,1.0,price,sl,loss1) || loss1>=0) return "skip: cannot price risk";
      lot=MathFloor((AccountInfoDouble(ACCOUNT_EQUITY)*InpRiskPct/100.0)/(-loss1)/step)*step;
   }
   if(lot<vmin) return "skip: lot below minimum";
   double loss=0;
   if(!OrderCalcProfit(type,_Symbol,lot,price,sl,loss)) return "skip: cannot price risk";
   double cap=RiskCap();
   if(-loss>cap) return StringFormat("skip: risk %.2f > cap %.2f",-loss,cap);

   if(!trade.PositionOpen(_Symbol,type,lot,price,sl,tp,"haiku") || trade.ResultRetcode()!=TRADE_RETCODE_DONE)
      return "order failed: "+trade.ResultRetcodeDescription();
   ulong t=MyPosition();
   if(t>0)
   {
      GlobalVariableSet(Key("atr."+(string)PositionGetInteger(POSITION_IDENTIFIER)),gPendingAtr);
      GlobalVariableSet(Key("dist."+(string)PositionGetInteger(POSITION_IDENTIFIER)),MathAbs(PositionGetDouble(POSITION_PRICE_OPEN)-sl));
      GlobalVariableSet(Key("spr."+(string)PositionGetInteger(POSITION_IDENTIFIER)),ask-bid);
      GlobalVariableSet(Key("risk."+(string)PositionGetInteger(POSITION_IDENTIFIER)),-loss);
      if(PositionGetDouble(POSITION_SL)==0 && !trade.PositionModify(t,sl,tp)) CloseMine("could not set SL");
   }
   return StringFormat("opened %.2f lot, risk %.2f USD",lot,-loss);
}

void ReadDecision()
{
   if(gPending=="" || !FileIsExist(DecisionFile(),FILE_COMMON)) return;
   int f=FileOpen(DecisionFile(),FILE_READ|FILE_TXT|FILE_ANSI|FILE_COMMON|FILE_SHARE_READ|FILE_SHARE_WRITE,0,CP_UTF8);
   if(f==INVALID_HANDLE) return;
   string id="", action="", reason=""; double k=1.0, tpk=0;
   while(!FileIsEnding(f))
   {
      string line=FileReadString(f);
      int p=StringFind(line,"="); if(p<1) continue;
      string key=StringSubstr(line,0,p), val=StringSubstr(line,p+1);
      if(key=="id") id=val; else if(key=="action") action=val; else if(key=="sl_atr") k=StringToDouble(val);
      else if(key=="tp_atr") tpk=StringToDouble(val); else if(key=="reason") reason=val;
   }
   FileClose(f);
   if(id!=gPending) return;
   gPending="";
   StringReplace(reason,"\"","'");
   string result="hold";
   if((long)(TimeTradeServer()-gLastBar)>InpMaxAnswerSec) result="skip: answer too late";
   else if(action=="BUY"||action=="SELL") result=Open(action=="BUY",k,tpk);
   else if(action=="CLOSE") { CloseMine("model"); result="close requested"; }
   LogRow(id,action,k,tpk,result,reason);
   gStatus=action+" -> "+result+" | "+reason;
}

void OnTradeTransaction(const MqlTradeTransaction &tx,const MqlTradeRequest &rq,const MqlTradeResult &rs)
{
   if(tx.type!=TRADE_TRANSACTION_DEAL_ADD || !HistoryDealSelect(tx.deal)) return;
   if(HistoryDealGetString(tx.deal,DEAL_SYMBOL)!=_Symbol) return;
   long entry=HistoryDealGetInteger(tx.deal,DEAL_ENTRY);
   if(entry!=DEAL_ENTRY_OUT && entry!=DEAL_ENTRY_OUT_BY) return;
   long pid=HistoryDealGetInteger(tx.deal,DEAL_POSITION_ID);
   double cprice=HistoryDealGetDouble(tx.deal,DEAL_PRICE), vol=HistoryDealGetDouble(tx.deal,DEAL_VOLUME);
   datetime ctime=(datetime)HistoryDealGetInteger(tx.deal,DEAL_TIME);
   string reason=EnumToString((ENUM_DEAL_REASON)HistoryDealGetInteger(tx.deal,DEAL_REASON));
   if(!HistorySelectByPosition(pid)) return;
   double profit=0, oprice=0; datetime otime=0; string side=""; bool mine=false;
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong d=HistoryDealGetTicket(i);
      profit+=HistoryDealGetDouble(d,DEAL_PROFIT)+HistoryDealGetDouble(d,DEAL_SWAP)+HistoryDealGetDouble(d,DEAL_COMMISSION);
      if(HistoryDealGetInteger(d,DEAL_ENTRY)==DEAL_ENTRY_IN)
      {
         mine=HistoryDealGetInteger(d,DEAL_MAGIC)==InpMagic;
         oprice=HistoryDealGetDouble(d,DEAL_PRICE); otime=(datetime)HistoryDealGetInteger(d,DEAL_TIME);
         side=HistoryDealGetInteger(d,DEAL_TYPE)==DEAL_TYPE_BUY?"BUY":"SELL";
      }
   }
   if(!mine) return;
   string rk=Key("risk."+(string)pid), ak=Key("atr."+(string)pid);
   double risk=GlobalVariableCheck(rk)?GlobalVariableGet(rk):0;
   string pk=(string)pid;
   double dist=GlobalVariableCheck(Key("dist."+pk))?GlobalVariableGet(Key("dist."+pk)):0;
   double atrE=GlobalVariableCheck(ak)?GlobalVariableGet(ak):0;
   double mfe=GlobalVariableCheck(Key("mfe."+pk))?GlobalVariableGet(Key("mfe."+pk)):0;
   double mae=GlobalVariableCheck(Key("mae."+pk))?GlobalVariableGet(Key("mae."+pk)):0;
   double sprE=GlobalVariableCheck(Key("spr."+pk))?GlobalVariableGet(Key("spr."+pk)):0;
   int    be=GlobalVariableCheck(Key("be."+pk))?1:0;
   double sprX=SymbolInfoDouble(_Symbol,SYMBOL_ASK)-SymbolInfoDouble(_Symbol,SYMBOL_BID);
   int f=FileOpen(DIR+_Symbol+"_trades_v2.csv",FILE_READ|FILE_WRITE|FILE_TXT|FILE_ANSI|FILE_COMMON|FILE_SHARE_READ,0,CP_UTF8);
   if(f==INVALID_HANDLE) return;
   if(FileSize(f)==0) FileWriteString(f,"open_time,close_time,minutes,position,side,lot,open_price,close_price,profit_usd,risk_usd,r,close_reason,atr_entry,sl_dist,spread_entry,spread_exit,mfe_r,mae_r,be_moved\n");
   FileSeek(f,0,SEEK_END);
   FileWriteString(f,StringFormat("%s,%s,%d,%I64d,%s,%.2f,%s,%s,%.2f,%.2f,%s,%s,%s,%s,%s,%s,%s,%s,%d\n",TimeToString(otime,TIME_DATE|TIME_SECONDS),
      TimeToString(ctime,TIME_DATE|TIME_SECONDS),(int)((ctime-otime)/60),pid,side,vol,DoubleToString(oprice,_Digits),DoubleToString(cprice,_Digits),
      profit,risk,risk>0?DoubleToString(profit/risk,2):"",reason,DoubleToString(atrE,_Digits),DoubleToString(dist,_Digits),
      DoubleToString(sprE,_Digits),DoubleToString(sprX,_Digits),dist>0?DoubleToString(mfe/dist,2):"",dist>0?DoubleToString(mae/dist,2):"",be));
   FileClose(f);
   GlobalVariableDel(rk); GlobalVariableDel(ak);
   string tags[]={"dist.","mfe.","mae.","spr.","be."};
   for(int i=0;i<ArraySize(tags);i++) GlobalVariableDel(Key(tags[i]+pk));
}

void OnTimer()
{
   Manage();
   ReadDecision();
   datetime bar=iTime(_Symbol,InpEntryTF,0);
   if(bar!=0 && bar!=gLastBar && TimeTradeServer()-bar<InpMaxAnswerSec)
   {
      string why="";
      bool can=CanOpen(why), has=MyPosition()>0;
      if(!can && !has) { gStatus="not asking: "+why; gLastBar=bar; }     // saves plan usage
      else if(WriteState(bar,can,why)) { gStatus="waiting for Haiku"; gLastBar=bar; }
   }
   Comment(StringFormat("HaikuTrader v0.17 DEMO  %s %s\nP/L today %.2f  week %.2f\n%s",
      _Symbol,EnumToString(InpEntryTF),RealisedSince(DayStart()),RealisedSince(WeekStart()),gStatus));
}
//+------------------------------------------------------------------+
