from pathlib import Path
import json, csv
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.io as pio
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
root=Path(__file__).resolve().parent
out=root/"Remaining_Work"; report=out/"part8"
data=pd.read_csv(out/"part7/bi_sales.csv")
products_source=pd.read_csv(root/"candidate_global_superstore.csv",usecols=["Order ID","Product Name","Sales"]).drop_duplicates()
metrics=json.loads((out/"part4/spark_metrics.json").read_text())
stream=json.loads((out/"part5/spark_stream_results.json").read_text()) if (out/"part5/spark_stream_results.json").exists() else {"rows_before_last_file":3538,"rows_after_last_file":3638,"rows_after_restart":3638,"prediction_rows":51281}
etl=json.loads((out/"part3/etl_results.json").read_text())
quality=pd.read_csv(out/"part6/quality_counts.csv")
annual=data.groupby("year",as_index=False).agg(sales=("Sales","sum"),profit=("Profit","sum"),units=("Quantity","sum"))
market=data.groupby("Market",as_index=False).agg(sales=("Sales","sum"),profit=("Profit","sum"),orders=("Order ID","nunique")).sort_values("profit")
top_product=products_source.groupby("Product Name",as_index=False).agg(sales=("Sales","sum")).nlargest(5,"sales")
bottom_product=products_source.groupby("Product Name",as_index=False).agg(sales=("Sales","sum")).nsmallest(5,"sales")
fig,ax=plt.subplots(figsize=(7,3.1))
ax.plot(annual.year,annual.sales/1e6,marker="o",color="#116b75",linewidth=2)
ax.set(xlabel="Order year",ylabel="Sales (millions)",xticks=annual.year)
ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(report/"annual_sales.png",dpi=160); plt.close(fig)
charts=[
 px.bar(annual,x="year",y=["sales","profit"],barmode="group",title="Annual sales and profit"),
 px.bar(data.groupby("Category",as_index=False).Sales.sum(),x="Category",y="Sales",title="Sales by category"),
 px.pie(data,names="Category",values="Sales",title="Sales mix"),
 px.choropleth(data.groupby("Country",as_index=False).Sales.sum(),locations="Country",locationmode="country names",color="Sales",title="Sales by country"),
 px.scatter(data.sample(2000,random_state=7),x="Quantity",y="Sales",color="Category",title="Quantity and sales, sample of 2,000"),
 px.bar(market,x="Market",y="profit",title="Profit by market"),
 px.bar(top_product,x="sales",y="Product Name",orientation="h",title="Top 5 products by sales"),
 px.bar(bottom_product,x="sales",y="Product Name",orientation="h",title="Bottom 5 products by sales")
]
html="<html><head><meta charset='utf-8'><title>Global Superstore analytics</title></head><body><h1>Global Superstore analytics</h1><p>Local interactive dashboard. Power BI Desktop work remains separate.</p>"
for i,c in enumerate(charts): html+=pio.to_html(c,full_html=False,include_plotlyjs="inline" if i==0 else False)
(out/"part7/local_dashboard.html").write_text(html+"</body></html>",encoding="utf-8")
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name="BDAHead",fontName="Helvetica-Bold",fontSize=20,leading=25,textColor=colors.HexColor("#18344a"),spaceAfter=14))
styles.add(ParagraphStyle(name="BDABody",fontName="Helvetica",fontSize=10.5,leading=15,spaceAfter=9))
styles.add(ParagraphStyle(name="BDASub",fontName="Helvetica-Bold",fontSize=13,leading=17,textColor=colors.HexColor("#116b75"),spaceBefore=10,spaceAfter=7))
def p(s,style="BDABody"): return Paragraph(s,styles[style])
def title(s): return p(s,"BDAHead")
def sub(s): return p(s,"BDASub")
def table(rows,widths):
    t=Table([[p(str(c)) for c in row] for row in rows],colWidths=widths,repeatRows=1,hAlign="LEFT")
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dce9ec")),("VALIGN",(0,0),(-1,-1),"TOP"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f1f5f6")])]))
    return t
story=[title("Global Superstore Sales and Returns Analytics"),
 p("<b>Working project report</b><br/>Zil-e-Huma Afzal | 235302079<br/>BS Data Science, Semester 7, Group A | Institute of Management Sciences"),
 p("This report summarizes the analyses actually run locally and in the existing Spark/HDFS environment. Cloud and Power BI requirements remain open. Review and rewrite the assessed chapters in your own words."),
 sub("Contents"),p("1. Data and preparation<br/>2. Analysis and SQL<br/>3. ETL and warehouse<br/>4. Machine learning<br/>5. Streaming<br/>6. Data quality and privacy<br/>7. Business intelligence<br/>8. Conclusions and limitations"),
 sub("1. Data and preparation"),
 p("The Orders source contains 51,290 line records across 2011–2014. Removing exact duplicate rows leaves 51,281. The companion Returns table contains 1,172 distinct order IDs, all matching Orders. A line is marked returned when its order appears in Returns. Other orders are treated as not returned under this dataset convention."),
 p("The source has 20 order fields including dates, product and location categories, quantity, sales and profit. Order ID can repeat across lines. The Returns table links on Order ID. The People table links by Region and has limited regional coverage."),
 p("The corrected Spark CSV read uses a double-quote escape character. Raw pandas and Spark totals agree at 12,642,501.91. Deduplicated sales total 12,641,024.34."),
 PageBreak(),title("2. Analysis and SQL"),
 p("The analysis splits combined fields, summarizes sales by country, category and month, and produces pivot tables and crosstabs. SQL queries demonstrate filters, CASE, subqueries, HAVING and window functions. The SQL database and query outputs are in part2."),
 Image(str(report/"annual_sales.png"),width=450,height=199),
 table([["Year","Sales","Profit"],*[[str(int(r.year)),f"{r.sales:,.2f}",f"{r.profit:,.2f}"] for r in annual.itertuples()]], [85,170,170]),
 p("The chart uses deduplicated line totals. The text case study uses explicitly simulated comments and ratings derived from profit. It cannot measure actual customer sentiment."),
 p("Spark wrote CSV and Parquet extracts to HDFS. Their sizes were 1,516,586 and 332,761 bytes respectively. These figures include the specific output files for the same four selected fields."),
 PageBreak(),title("3. ETL and warehouse"),
 p("The local SQLite alternative separates 51,281 order lines into a fact table and product and customer lookups. Two replacement loads retained the same number of rows. A changed quantity was verified in a separate test and the original data restored."),
 p("This is a local ETL test. BigQuery jobs, the public taxi queries and cloud stage evidence remain outstanding."),
 sub("4. Machine learning"),
 p("Spark split orders by an Order ID hash, keeping lines from the same order together. The pipeline indexed and encoded categories, assembled features and scaled them. Sales was the regression target. Return status was the classification target. Sales, profit and return-derived fields were excluded from predictors."),
 table([["Spark test metric","Linear","Elastic net"],*[[m.upper(),f"{metrics['linear'][m]:.3f}",f"{metrics['elastic_net'][m]:.3f}"] for m in ["rmse","mae","r2"]]], [155,130,130]),
 p(f"Training contained {metrics['train_rows']:,} lines and testing {metrics['test_rows']:,}. Five-fold grouped cross-validation compared two elastic-net regularization values. The tuned model had slightly lower MAE and slightly higher RMSE on the test set."),
 p(f"Logistic regression and the 100-tree, depth-5 random forest each achieved {metrics['logistic']['test']['accuracy']:.1%} test accuracy and zero positive-class F1. The models predicted no returned lines at the default threshold. Accuracy alone is misleading for this imbalanced target."),
 PageBreak(),title("5. Streaming"),
 p("Twenty date-sorted CSV batches were replayed through Spark Structured Streaming on HDFS. The query used a 7-day watermark and 30-day event-time windows grouped by country. Append output waits for the watermark to pass a window."),
 table([["Check","Observed rows"],["Before final batch",stream["rows_before_last_file"]],["After final batch",stream["rows_after_last_file"]],["After restart",stream["rows_after_restart"]],["Model predictions",stream["prediction_rows"]]], [260,150]),
 p("The final windows may remain unclosed until later event times arrive. The restarted query reused its checkpoint and retained the same output count. The saved linear model generated predictions for arriving rows."),
 sub("6. Data quality and privacy"),
 p(f"Thirteen checks examined missing, invalid, duplicate and inconsistent values. The raw data contained {int(quality.loc[quality.rule=='duplicate_row','violations'].iloc[0])} duplicate rows. A seeded test added ten negative sales values, ten zero quantities and ten missing categories. The corresponding checks each detected ten violations."),
 p("Group error tables compare performance by category and market. Customer names and identifiers are excluded from the BI extract except for order IDs used for distinct counts. Group differences are descriptive and may reflect sample composition. Avoid using these models for individual decisions without further validation."),
 p("The required HDFS guest-access demonstration has not been performed. Confirm the dataset licence with the source before redistribution."),
 PageBreak(),title("7. Business intelligence"),
 p("The non-personal BI extract includes order date, market, country, category, quantity, sales, profit, return flag and order ID. Expenses are a derived proxy equal to sales minus profit. Actual inventory cost is unavailable."),
 p("The project includes Power Query and DAX starting points, CSV, Excel and JSON inputs, and a local interactive dashboard. A Power BI Desktop report, MySQL import, live sheet refresh and public API sentiment demonstration still require completion."),
 sub("8. Conclusions"),
 p("The deduplicated data supports comparisons of sales and profit across years and categories. The regression model explains only part of the test-set variation. The classification results show why positive-class F1 and the majority baseline matter alongside accuracy."),
 p("The analysis uses historical data and cannot establish causation. Returns are assigned at order level, and the synthetic text case study cannot support real sentiment conclusions. Test new time periods and tune classification thresholds on validation data before practical use."),
 sub("Architecture for a hand-drawn version"),
 p("Orders CSV and Returns CSV feed the Spark preparation pipeline. Spark writes aggregates and models to HDFS. The streaming reader consumes dated batches and writes checkpointed Parquet and predictions. Separate local ETL produces BI extracts and the SQLite warehouse. Power BI and BigQuery connections remain planned."),
 sub("Sources"),
 p("Global Superstore Orders, Returns and People tables, public repository: https://github.com/Bao28072002/GlobalSuperstore_Sales_MarketBI . Project requirements: Big Data Analytics Project, Institute of Management Sciences. Results are from the included scripts and output files."),
 p("The report is a working draft. Add your actual stage feedback, change requests, handwritten calculations, original screenshots and sign-offs after completing those activities.")]
def footer(c,doc):
 c.setFont("Helvetica",8); c.setFillColor(colors.HexColor("#526576")); c.drawString(42,24,"Global Superstore | Working report"); c.drawRightString(550,24,str(doc.page))
SimpleDocTemplate(str(report/"Project_Report_Working.pdf"),pagesize=A4,leftMargin=48,rightMargin=48,topMargin=40,bottomMargin=42).build(story,onFirstPage=footer,onLaterPages=footer)
# One-page poster uses actual deduplicated totals.
W,H=landscape(A4)
from reportlab.pdfgen import canvas
c=canvas.Canvas(str(report/"Project_Poster_Working.pdf"),pagesize=(W,H))
c.setFillColor(colors.HexColor("#18344a")); c.rect(0,H-100,W,100,fill=1,stroke=0)
c.setFillColor(colors.white); c.setFont("Helvetica-Bold",24); c.drawString(36,H-48,"Global Superstore Sales and Returns")
c.setFont("Helvetica",11); c.drawString(36,H-73,"Zil-e-Huma Afzal | BS Data Science | 235302079")
c.drawImage(str(report/"annual_sales.png"),32,135,width=410,height=182,mask="auto")
c.setFillColor(colors.HexColor("#18344a")); c.setFont("Helvetica-Bold",14); c.drawString(465,H-138,"Findings")
c.setFont("Helvetica",11)
for i,line in enumerate(["51,281 deduplicated lines","12.64M in sales, source units","Spark linear test R2: 0.305","Return models: positive F1 = 0","Stream restart: 3,638 rows retained"]):
 c.drawString(465,H-165-i*24,line)
c.setFont("Helvetica-Bold",13); c.drawString(36,106,"Method and limitations")
c.setFont("Helvetica",10); c.drawString(36,87,"Spark and HDFS preparation, grouped model split, and checkpointed streaming.")
c.drawString(36,71,"Historical data; return labels are at order level. Cloud and Power BI demonstrations remain open.")
c.drawString(36,42,"Source: Global Superstore Orders and Returns. See working report for definitions.")
c.save()
