import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
const { Presentation, PresentationFile } = await import(pathToFileURL("C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs").href);
const root=process.cwd(), out=path.join(root,"Remaining_Work","part8");
const metrics=JSON.parse(await fs.readFile(path.join(root,"Remaining_Work/part4/spark_metrics.json"),"utf8"));
const stream=JSON.parse(await fs.readFile(path.join(root,"Remaining_Work/part5/spark_stream_results.json"),"utf8"));
const deck=Presentation.create({slideSize:{width:1280,height:720}});
const ink="#18344A", teal="#116B75", muted="#526576";
function box(slide,name,text,x,y,w,h,size,color=ink,bold=false){
 const s=slide.shapes.add({name,geometry:"textbox",position:{left:x,top:y,width:w,height:h},fill:"none",line:{style:"solid",fill:"none",width:0}});
 s.text=text; s.text.style={fontSize:size+"pt",color,bold,fontFamily:"Arial"}; return s;
}
function slide(title,kicker,lines,foot){
 const s=deck.slides.add(); s.background.fill="#FFFFFF";
 box(s,"kicker",kicker,65,40,1100,32,15,teal,true);
 box(s,"Title",title,65,85,1145,90,32,ink,true);
 lines.forEach((line,i)=>box(s,"point"+i,line,80,190+i*105,1110,90,23,ink));
 box(s,"source",foot,65,666,1150,35,12,muted);
 return s;
}
{
 const s=deck.slides.add(); s.background.fill=ink;
 box(s,"Title","Global Superstore\nSales and Returns Analytics",70,185,1100,190,40,"#FFFFFF",true);
 box(s,"subtitle","Zil-e-Huma Afzal  |  235302079\nBS Data Science, Semester 7, Group A",72,400,1100,95,21,"#D8E9EA");
}
{
 const s=slide("Sales rose across the four years","01  DATA AND ANALYSIS",[],
 "Source: Global Superstore Orders and Returns. Deduplicated line totals.");
 const bytes=await fs.readFile(path.join(out,"annual_sales.png"));
 s.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:"image/png",alt:"Annual sales chart",fit:"contain",position:{left:70,top:180,width:680,height:390}});
 box(s,"detail","51,281 lines after removing 9 duplicates.\n\nThe Returns table links 1,172 distinct order IDs.",790,210,410,300,21,ink);
}
slide("SQL and ETL produced reusable tables","02  PROCESSING",[
 "SQL grouped sales by year and category and calculated running totals.",
 "The local warehouse retained 51,281 lines after two replacement loads.",
 "Spark wrote CSV and Parquet extracts to HDFS. Parquet used fewer bytes."
],"Source: Part 2 SQL outputs, Part 3 ETL results and HDFS size checks.");
slide("Return classification needs a better threshold","03  MACHINE LEARNING",[
 `Linear regression test RMSE: ${metrics.linear.rmse.toFixed(2)}. R²: ${metrics.linear.r2.toFixed(3)}.`,
 `Logistic and forest test accuracy: ${(metrics.logistic.test.accuracy*100).toFixed(1)}%. Positive F1: 0 for both.`,
 "Orders stayed together in the train and test split. Evaluate thresholds on validation data."
],"Source: Spark model metrics. Return labels are assigned at order level.");
slide("Streaming retained its output after restart","04  STREAMING",[
 "Twenty dated batches fed 30-day windows with a 7-day watermark.",
 `Window rows increased from ${stream.rows_before_last_file} to ${stream.rows_after_last_file} after the last batch.`,
 `Restart retained ${stream.rows_after_restart} window rows. The model produced ${stream.prediction_rows} predictions.`
],"Source: Spark Structured Streaming result and checkpoint counts.");
slide("Quality checks detected the injected errors","05  QUALITY AND LIMITS",[
 "The source contained 9 exact duplicate rows.",
 "Seed 7 added 10 negative sales values, 10 zero quantities and 10 missing categories.",
 "Each corresponding check found 10 violations. Synthetic comments cannot measure customer sentiment."
],"Source: Spark quality checks and labelled synthetic case study.");
slide("Further demonstrations remain open","06  CONCLUSION",[
 "Use the historical summaries for exploration. Validate predictions on later data before deployment.",
 "The local BI dashboard and Power Query and DAX files provide a starting point.",
 "BigQuery, Power BI, original evidence and stage reviews still need completion."
],"Working presentation. Source: included report and analysis outputs.");
const preview=path.join(root,"tmp","slide_previews"); await fs.mkdir(preview,{recursive:true});
for (const [i,s] of deck.slides.items.entries()){
 const png=await deck.export({slide:s,format:"png",scale:1});
 await fs.writeFile(path.join(preview,`slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
const pptx=await PresentationFile.exportPptx(deck);
await pptx.save(path.join(out,"Project_Presentation_Working.pptx"));
