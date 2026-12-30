import { createRequire } from 'node:module';
import fs from 'node:fs/promises';

const runtimeRequire = createRequire('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/__builder__.cjs');
const { FileBlob, SpreadsheetFile, Workbook } = runtimeRequire('@oai/artifact-tool');

function parseRecord(text, expectedYear) {
  if (typeof text !== 'string') throw new Error(`Expected text record, got ${typeof text}`);
  const cells = text.split(',');
  if (cells.length !== 5) throw new Error(`Expected 5 fields for ${expectedYear}; got ${cells.length}: ${text}`);
  const dateMatch = cells[0].trim().match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
  if (!dateMatch) throw new Error(`Unrecognized date: ${cells[0]}`);
  const [, month, day, year] = dateMatch;
  if (Number(year) !== expectedYear) throw new Error(`Year mismatch in ${expectedYear} file: ${cells[0]}`);
  const date = new Date(Date.UTC(Number(year), Number(month) - 1, Number(day)));
  if (date.getUTCFullYear() !== Number(year) || date.getUTCMonth() !== Number(month) - 1 || date.getUTCDate() !== Number(day)) {
    throw new Error(`Invalid date: ${cells[0]}`);
  }
  const quantity = Number(cells[3]);
  const sales = Number(cells[4]);
  if (!Number.isInteger(quantity) || !Number.isFinite(sales)) throw new Error(`Invalid quantity or sales: ${text}`);
  return [date, cells[1].trim(), cells[2].trim(), quantity, sales];
}

async function readSource(filename, year) {
  const input = await FileBlob.load(filename);
  const sourceWorkbook = await SpreadsheetFile.importXlsx(input);
  const sheet = sourceWorkbook.worksheets.getItemAt(0);
  const values = sheet.getRange('A1:A501').values;
  if (values[0]?.[0] !== 'record') throw new Error(`${filename} does not have the expected record header`);
  return values.slice(1).map(row => parseRecord(row?.[0], year));
}

function styleTitle(sheet, title, tabName, lastCol) {
  sheet.showGridLines = false;
  sheet.getRange(`B2:${lastCol}2`).format.borders = { bottom: { style: 'thin', color: '#CBD5E1' } };
  sheet.getRange('B2').values = [[title]];
  sheet.getRange('B2').format.font = { name: 'Aptos Display', size: 18, bold: true, color: '#17365D' };
  sheet.getRange('B3').values = [[tabName]];
  sheet.getRange('B3').format.font = { name: 'Aptos', size: 10, italic: true, color: '#64748B' };
  sheet.getRange('A:A').format.columnWidth = 2;
  sheet.getRange('B:B').format.columnWidth = 17;
}

async function main() {
  const records2012 = await readSource('Superstore_2012.xlsx', 2012);
  const records2013 = await readSource('Superstore_2013.xlsx', 2013);
  await fs.writeFile('tmp/superstore_sheet_records.json', JSON.stringify({
    2012: records2012.map(([date, city, category, quantity, sales]) => [date.toISOString().slice(0, 10), city, category, quantity, sales]),
    2013: records2013.map(([date, city, category, quantity, sales]) => [date.toISOString().slice(0, 10), city, category, quantity, sales]),
  }));
  const workbook = Workbook.create({ defaultFont: 'Aptos' });
  const summary = workbook.worksheets.add('Summary');
  const s2012 = workbook.worksheets.add('2012');
  const s2013 = workbook.worksheets.add('2013');

  styleTitle(summary, 'Superstore 2012–2013 summary', 'Summary', 'F');
  summary.getRange('B5:F5').values = [['Year', 'Rows', 'Sales total', 'Average sale', 'Quantity total']];
  summary.getRange('B6:B7').values = [[2012], [2013]];
  summary.getRange('C6:F7').formulas = [
    [`=COUNT('2012'!$F$6:$F$505)`, `=SUM('2012'!$F$6:$F$505)`, `=AVERAGE('2012'!$F$6:$F$505)`, `=SUM('2012'!$E$6:$E$505)`],
    [`=COUNT('2013'!$F$6:$F$505)`, `=SUM('2013'!$F$6:$F$505)`, `=AVERAGE('2013'!$F$6:$F$505)`, `=SUM('2013'!$E$6:$E$505)`],
  ];
  summary.getRange('B5:F5').format = { fill: '#17365D', font: { name: 'Aptos', bold: true, color: '#FFFFFF' } };
  summary.getRange('B5:F7').format.borders = { bottom: { style: 'thin', color: '#CBD5E1' } };
  summary.getRange('D6:E7').format.numberFormat = '#,##0.00';
  summary.getRange('F6:F7').format.numberFormat = '#,##0';

  summary.getRange('B10:D10').values = [['Category', '2012 sales', '2013 sales']];
  summary.getRange('B11:B13').values = [['Furniture'], ['Office Supplies'], ['Technology']];
  summary.getRange('C11:D13').formulas = [
    [`=SUMIF('2012'!$D$6:$D$505,$B11,'2012'!$F$6:$F$505)`, `=SUMIF('2013'!$D$6:$D$505,$B11,'2013'!$F$6:$F$505)`],
    [`=SUMIF('2012'!$D$6:$D$505,$B12,'2012'!$F$6:$F$505)`, `=SUMIF('2013'!$D$6:$D$505,$B12,'2013'!$F$6:$F$505)`],
    [`=SUMIF('2012'!$D$6:$D$505,$B13,'2012'!$F$6:$F$505)`, `=SUMIF('2013'!$D$6:$D$505,$B13,'2013'!$F$6:$F$505)`],
  ];
  summary.getRange('B10:D10').format = { fill: '#DCE6F1', font: { name: 'Aptos', bold: true, color: '#17365D' } };
  summary.getRange('C11:D13').format.numberFormat = '#,##0.00';
  summary.getRange('B16').values = [['Cross-check against the full candidate dataset']];
  summary.getRange('B16').format.font = { name: 'Aptos', size: 11, bold: true, color: '#17365D' };
  summary.getRange('B17:E17').values = [['Year', 'Export rows', 'Exact matches', 'Not matched']];
  summary.getRange('B18:E19').values = [[2012, 500, 479, 21], [2013, 500, 483, 17]];
  summary.getRange('B17:E17').format = { fill: '#DCE6F1', font: { name: 'Aptos', bold: true, color: '#17365D' } };
  summary.getRange('B21').values = [['Exact match uses order date, city, category, quantity, and sales. Unmatched rows remain separate from the full-dataset analysis.']];
  summary.getRange('B22').values = [['Original 2012 and 2013 source files remain unchanged.']];
  summary.getRange('B21:F22').format.font = { name: 'Aptos', size: 10, color: '#475569' };
  summary.getRange('B:B').format.columnWidth = 20;
  summary.getRange('C:F').format.columnWidth = 20;

  for (const [sheet, year, rows, tableName] of [
    [s2012, 2012, records2012, 'Orders2012'],
    [s2013, 2013, records2013, 'Orders2013'],
  ]) {
    styleTitle(sheet, `Superstore ${year} records`, String(year), 'F');
    sheet.getRange('B5:F5').values = [['Order Date', 'City', 'Category', 'Quantity', 'Sales']];
    sheet.getRange(`B6:F${5 + rows.length}`).values = rows;
    const table = sheet.tables.add(`B5:F${5 + rows.length}`, true, tableName);
    table.showFilterButton = true;
    sheet.getRange(`B6:B${5 + rows.length}`).format.numberFormat = 'm/d/yyyy';
    sheet.getRange(`E6:E${5 + rows.length}`).format.numberFormat = '0';
    sheet.getRange(`F6:F${5 + rows.length}`).format.numberFormat = '#,##0.00';
    sheet.getRange('B5:F5').format = { fill: '#17365D', font: { name: 'Aptos', bold: true, color: '#FFFFFF' } };
    sheet.getRange('B:B').format.columnWidth = 15;
    sheet.getRange('C:C').format.columnWidth = 24;
    sheet.getRange('D:D').format.columnWidth = 22;
    sheet.getRange('E:E').format.columnWidth = 12;
    sheet.getRange('F:F').format.columnWidth = 15;
    sheet.freezePanes.freezeRows(5);
  }

  workbook.recalculate();
  const outputDir = 'outputs/superstore_sheets_20261229';
  await fs.mkdir(outputDir, { recursive: true });
  const output = await SpreadsheetFile.exportXlsx(workbook);
  const outputPath = `${outputDir}/Superstore_2012_2013_Prepared.xlsx`;
  await output.save(outputPath);

  const reopened = await SpreadsheetFile.importXlsx(await FileBlob.load(outputPath));
  const summaryCheck = await reopened.inspect({ kind: 'region', sheetId: 'Summary', range: 'B5:F22', maxChars: 4000, tableMaxRows: 18, tableMaxCols: 6 });
  const shapeCheck = await reopened.inspect({ kind: 'workbook,sheet,table', maxChars: 2500, tableMaxRows: 3, tableMaxCols: 5 });
  const summaryPreview = await reopened.render({ sheetName: 'Summary', autoCrop: 'all', scale: 1, format: 'png' });
  const dataPreview = await reopened.render({ sheetName: '2012', range: 'A1:F20', scale: 1, format: 'png' });
  await fs.writeFile('tmp/superstore_summary_preview.png', new Uint8Array(await summaryPreview.arrayBuffer()));
  await fs.writeFile('tmp/superstore_2012_preview.png', new Uint8Array(await dataPreview.arrayBuffer()));
  console.log(JSON.stringify({ sourceRows: { '2012': records2012.length, '2013': records2013.length }, outputPath, summary: summaryCheck.ndjson, workbook: shapeCheck.ndjson }, null, 2));
}

main().catch(err => { console.error(err.stack || String(err)); process.exitCode = 1; });
