import pandas as pd, numpy as np
from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter
D="data/"  # run from the repo root: python powerbi/build_model.py
AS_OF=pd.Timestamp("2026-10-27")
ql=lambda s: s.dt.year.astype(str)+"-Q"+s.dt.quarter.astype(str)

opp=pd.read_csv(D+"opportunities.csv",parse_dates=["created_at","close_date","last_stage_change_at"])
own=pd.read_csv(D+"owners.csv",parse_dates=["start_date","end_date"])
quo=pd.read_csv(D+"quotas.csv",parse_dates=["quarter_start"])
leads=pd.read_csv(D+"leads.csv",parse_dates=["created_at","mql_at","sql_at"])
hist=pd.read_csv(D+"opportunity_stage_history.csv",parse_dates=["entered_at","exited_at"])

o=pd.DataFrame({
 "opportunity_id":opp.opportunity_id,"owner_id":opp.owner_id,
 "created_date":opp.created_at.dt.normalize(),"close_date":opp.close_date,
 "stage":opp.stage,"amount":opp.amount,
 "is_closed":opp.is_closed,"is_won":opp.is_won,"is_open":~opp.is_closed,
 "lost_reason":opp.lost_reason.fillna(""),"forecast_category":opp.forecast_category,
 "source":opp.source,"segment":opp.segment,"region":opp.region,
 "close_date_pushes":opp.close_date_pushes,
 "last_stage_change_date":opp.last_stage_change_at.dt.normalize(),
})
o["close_quarter"]=ql(opp.close_date)
o["cycle_days"]=(opp.close_date-opp.created_at.dt.normalize()).dt.days
o["past_due"]=(~opp.is_closed)&(opp.close_date<AS_OF)
o["stale_30d"]=(~opp.is_closed)&(opp.last_stage_change_at<AS_OF-pd.Timedelta(days=30))
o["pushed_2plus"]=(~opp.is_closed)&(opp.close_date_pushes>=2)
o["at_risk"]=o.past_due|o.stale_30d|o.pushed_2plus
o["pipeline_health"]=np.where(opp.is_closed,"Closed",np.where(o.at_risk,"At risk","Clean"))

l=pd.DataFrame({
 "lead_id":leads.lead_id,"created_date":leads.created_at.dt.normalize(),
 "source":leads.source,"segment":leads.segment,"region":leads.region,
 "sdr_owner_id":leads.sdr_owner_id,
 "is_mql":leads.mql_at.notna(),"is_sql":leads.sql_at.notna(),
 "has_opportunity":leads.opportunity_id.notna(),
})
won_ids=set(opp.loc[opp.is_won,"lead_id"])
l["is_won"]=leads.lead_id.isin(won_ids)

q=quo.merge(own[["owner_id","region","segment"]],on="owner_id")
q["quarter"]=q.quarter.str[:4]+"-Q"+q.quarter.str[-1]
q=q[["owner_id","quarter","quarter_start","quota","region","segment"]]

ow=own.copy(); ow["segment"]=ow.segment.fillna(""); ow["is_active"]=ow.end_date.isna()
ow=ow[["owner_id","owner_name","role","segment","region","start_date","is_active"]]

h=hist.merge(opp[["opportunity_id","owner_id","segment","region"]],on="opportunity_id")
h["days_in_stage"]=((h.exited_at-h.entered_at).dt.total_seconds()/86400).round(2)
h=h[h.stage.isin(["Discovery","Demo","Proposal","Negotiation"])&h.exited_at.notna()]
h=pd.DataFrame({"opportunity_id":h.opportunity_id,"owner_id":h.owner_id,"stage":h.stage,
  "entered_date":h.entered_at.dt.normalize(),"exited_date":h.exited_at.dt.normalize(),
  "days_in_stage":h.days_in_stage,"segment":h.segment,"region":h.region})

cal=pd.DataFrame({"date":pd.date_range("2025-01-01","2027-03-31")})
cal["year"]=cal.date.dt.year; cal["quarter"]=ql(cal.date)
cal["month_start"]=cal.date.values.astype("datetime64[M]")
cal["month"]=cal.date.dt.strftime("%Y-%m")

stages=pd.DataFrame({"stage":["Discovery","Demo","Proposal","Negotiation","Closed Won","Closed Lost"],
 "stage_order":[1,2,3,4,5,6],"default_probability":[0.10,0.25,0.50,0.75,1.0,0.0]})
regions=pd.DataFrame({"region":["AMER","EMEA","APAC"]})
segments=pd.DataFrame({"segment":["SMB","Mid-Market","Enterprise"],"segment_order":[1,2,3]})
sources=pd.DataFrame({"source":sorted(opp.source.unique())})

tabs={"Opportunities":o,"Leads":l,"Quotas":q,"Owners":ow,"StageHistory":h,"Calendar":cal,
      "Stages":stages,"Regions":regions,"Segments":segments,"Sources":sources}
wb=Workbook(); wb.remove(wb.active)
for name,df in tabs.items():
    ws=wb.create_sheet(name)
    ws.append(list(df.columns))
    for row in df.itertuples(index=False):
        ws.append([None if (isinstance(v,float) and np.isnan(v)) or v is pd.NaT else (v.to_pydatetime() if isinstance(v,pd.Timestamp) else (bool(v) if isinstance(v,(np.bool_,)) else (v.item() if isinstance(v,np.generic) else v))) for v in row])
    ref=f"A1:{get_column_letter(len(df.columns))}{len(df)+1}"
    t=Table(displayName=name,ref=ref); t.tableStyleInfo=TableStyleInfo(name="TableStyleMedium2",showRowStripes=True)
    ws.add_table(t); ws.freeze_panes="A2"
    for i,c in enumerate(df.columns,1):
        ws.column_dimensions[get_column_letter(i)].width=max(12,min(28,len(c)+4))
        if "date" in c or c in("quarter_start","month_start"):
            for cell in ws[get_column_letter(i)][1:]: cell.number_format="yyyy-mm-dd"
wb.save("powerbi/revops_powerbi_model.xlsx")
for k,v in tabs.items(): print(k,v.shape)

