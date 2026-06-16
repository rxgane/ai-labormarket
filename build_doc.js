const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun,
        Footer, AlignmentType, LevelFormat, FootnoteReferenceRun,
        HeadingLevel, BorderStyle, WidthType, ShadingType, PageNumber } = require("docx");

// ---------- helpers ----------
const P = (text, opts = {}) => new Paragraph({
  spacing: { after: opts.after ?? 140, before: opts.before ?? 0 },
  alignment: opts.align,
  children: Array.isArray(text) ? text : [new TextRun({ text, ...opts.run })],
});
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const bullet = (children) => new Paragraph({
  numbering: { reference: "bullets", level: 0 }, spacing: { after: 100 },
  children: Array.isArray(children) ? children : [new TextRun(children)],
});
const numbered = (children) => new Paragraph({
  numbering: { reference: "recs", level: 0 }, spacing: { after: 120 },
  children: Array.isArray(children) ? children : [new TextRun(children)],
});
const R = (text, opts = {}) => new TextRun({ text, ...opts });
const B = (text) => new TextRun({ text, bold: true });
const FN = (n) => new FootnoteReferenceRun(n);

const border = { style: BorderStyle.SINGLE, size: 1, color: "BBBBBB" };
const borders = { top: border, bottom: border, left: border, right: border };
const cell = (text, w, opts = {}) => new TableCell({
  borders, width: { size: w, type: WidthType.DXA },
  margins: { top: 60, bottom: 60, left: 110, right: 110 },
  shading: opts.head ? { fill: "E8EFE9", type: ShadingType.CLEAR }
         : opts.fill ? { fill: opts.fill, type: ShadingType.CLEAR } : undefined,
  children: [new Paragraph({
    spacing: { after: 0 },
    alignment: opts.right ? AlignmentType.RIGHT : undefined,
    children: [new TextRun({ text, bold: !!opts.head || !!opts.bold, size: 20 })],
  })],
});

// ---------- table 1: the state of AI spending ----------
const t1w = [4400, 2160, 2800];
const t1 = new Table({
  width: { size: 9360, type: WidthType.DXA }, columnWidths: t1w,
  rows: [
    new TableRow({ children: [cell("Indicator", t1w[0], { head: true }), cell("Value (mid-2026)", t1w[1], { head: true }), cell("Source", t1w[2], { head: true })] }),
    new TableRow({ children: [cell("Total compensation of U.S. employees", t1w[0]), cell("$16.08 trillion / yr", t1w[1], { right: true }), cell("BEA, via FRED (Q1 2026)", t1w[2])] }),
    new TableRow({ children: [cell("Expected 2026 U.S. business spending on AI", t1w[0]), cell("≈ $280 billion", t1w[1], { right: true }), cell("Atlanta Fed CFO Survey", t1w[2])] }),
    new TableRow({ children: [cell("AI spending as a share of payroll", t1w[0], { bold: true }), cell("1.7%", t1w[1], { right: true, bold: true }), cell("computed", t1w[2])] }),
    new TableRow({ children: [cell("Firms currently using AI at all", t1w[0]), cell("20.6%", t1w[1], { right: true }), cell("Census Bureau BTOS", t1w[2])] }),
    new TableRow({ children: [cell("AI spend per employee — median firm", t1w[0]), cell("$137 / yr   (0.1% of avg. pay)", t1w[1], { right: true }), cell("Ramp transaction data", t1w[2])] }),
    new TableRow({ children: [cell("AI spend per employee — top 1% of firms", t1w[0]), cell("$89,400 / yr   (88% of avg. pay)", t1w[1], { right: true }), cell("Ramp transaction data", t1w[2])] }),
    new TableRow({ children: [cell("Global corporate AI investment, 2024 → 2025", t1w[0]), cell("$219B → $490B", t1w[1], { right: true }), cell("Stanford AI Index", t1w[2])] }),
  ],
});

// ---------- table 2: the flip table ----------
const t2w = [2800, 1500, 1900, 1450, 1710];
const t2rows = [
  ["Routine support reply", "$5", "$1", "≈ 2023", "87%"],
  ["First draft of copy or a post", "$174", "$33", "≈ 2024", "83%"],
  ["Junior coding task", "$598", "$156", "≈ late 2024", "80%"],
  ["Average professional task", "$363", "$137", "≈ 2025", "73%"],
  ["Contract first-pass review", "$500", "$272", "≈ late 2025", "62%"],
  ["Expert analysis memo", "$629", "$599", "now (2026)", "50%"],
  ["Novel judgment / research", "$1,440", "$3,543", "≈ 2028", "17%"],
];
const t2 = new Table({
  width: { size: 9360, type: WidthType.DXA }, columnWidths: t2w,
  rows: [
    new TableRow({ children: [
      cell("Task", t2w[0], { head: true }), cell("Human cost", t2w[1], { head: true }),
      cell("AI cost, fully checked", t2w[2], { head: true }), cell("Crossover", t2w[3], { head: true }),
      cell("Max. possible saving", t2w[4], { head: true })] }),
    ...t2rows.map((r, i) => new TableRow({ children: r.map((v, j) =>
      cell(v, t2w[j], { right: j > 0, fill: i === 6 ? "FBEAE6" : i === 5 ? "FdF3E0" : undefined })) })),
  ],
});

// ---------- footnotes ----------
const fnP = (t) => new Paragraph({ children: [new TextRun({ text: t, size: 18 })] });
const footnotes = {
  1: { children: [fnP("Compensation of employees, U.S. Bureau of Economic Analysis, Q1 2026 (seasonally adjusted annual rate), retrieved from FRED series COE. Employment: BLS Current Employment Statistics, May 2026, FRED series PAYEMS and USPRIV.")] },
  2: { children: [fnP("Altig et al., “How Much Are Firms Spending on AI (and What Will Happen to Headcounts)?” Federal Reserve Bank of Atlanta macroblog, May 6, 2026. The CFO Survey is run jointly by the Atlanta Fed, Richmond Fed, and Duke University. Firms reported $1,358 per employee in 2025 and expect $2,068 in 2026 (employment-weighted).")] },
  3: { children: [fnP("U.S. Census Bureau, Business Trends and Outlook Survey, national estimates, survey cycle 11 of 2026 (collected May–June 2026): 20.6% of businesses report using AI in the last two weeks; 23.7% expect to use it within six months.")] },
  4: { children: [fnP("Ramp Economics Lab, “How Much Does It Cost to Be AI-Pilled?” June 2026, based on corporate card and bill-pay records of more than 70,000 U.S. businesses. Monthly AI spend per employee: median firm $11.38; top decile $611; top percentile $7,449.")] },
  5: { children: [fnP("Stanford Institute for Human-Centered AI, AI Index, corporate investment in AI (includes private investment, public offerings, M&A); data retrieved from Our World in Data, June 2026.")] },
  6: { children: [fnP("OpenAI, “GDPval: Evaluating AI Model Performance on Real-World Economically Valuable Tasks,” arXiv:2510.04374 (2025): 1,320 tasks across 44 occupations; expert completion averaged 404 minutes ($361); expert review of one output averaged 109 minutes ($86); model win-or-tie rate against experts rose from 12% (GPT-4o, 2024) to 47.6% (Claude Opus 4.1, September 2025).")] },
  7: { children: [fnP("Frontier-model rankings on these tasks are tracked publicly at Artificial Analysis (GDPval-AA). Capability trend: METR, “Task-Completion Time Horizons of Frontier AI Models” — the task length completed at 50% reliability is roughly 12 hours as of mid-2026 and has been doubling about every four months. Price trend: Epoch AI — inference prices at constant capability have fallen roughly tenfold per year.")] },
  8: { children: [fnP("OpenAI (GDPval paper, ibid.) independently computed that a “review-and-redo” workflow with GPT-5 was already 1.39× faster and 1.63× cheaper than unaided experts in September 2025 — an independent calibration consistent with the average measurable task being near break-even.")] },
  9: { children: [fnP("Brynjolfsson, Chandar, and Chen, “Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence,” Stanford Digital Economy Lab (2025), using ADP payroll microdata: a roughly 16% relative employment decline for workers aged 22–25 in the most AI-exposed occupations, with stable employment for experienced workers in the same occupations.")] },
  10: { children: [fnP("Wages: BLS Occupational Employment and Wage Statistics, May 2025 national mean hourly wages, retrieved via the BLS public API (customer-service representatives $22.40; writers $41.39; software developers $71.20; lawyers $89.35; financial analysts $56.15), loaded by 1.4× for benefits and overhead. All data, scripts, and the formal model are available from the author and reproduce with one command.")] },
  11: { children: [fnP("Daron Acemoglu, “The Simple Macroeconomics of AI,” NBER Working Paper 32487 (2024), assumes 23% of AI-exposed tasks are cost-effective to automate within ten years; Svanberg et al., “Beyond AI Exposure” (MIT FutureTech, 2024) estimate the analogous figure for computer vision. The framework here replaces that assumption with a measurable quantity — the checking ratio.")] },
  12: { children: [fnP("See the Brookings Institution proposal “Counting AI: A blueprint to integrate AI investment and use data into U.S. national statistics” (2025). The Census Bureau’s Federal Statistical Research Data Centers already allow approved researchers to link BTOS responses to payroll records — the missing piece is a dollar-denominated AI spending question.")] },
};

// ---------- document text ----------
const children = [
  new Paragraph({
    spacing: { after: 60 },
    children: [new TextRun({ text: "The Checking Cost", bold: true, size: 52 })],
  }),
  new Paragraph({
    spacing: { after: 120 },
    children: [new TextRun({ text: "How the cost of checking, not the cost of computing, decides which work AI takes", size: 28, color: "444444" })],
  }),
  new Paragraph({
    spacing: { after: 280 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "0F6E56", space: 4 } },
    children: [new TextRun({ text: "Ram Ganeshan · Raymond A. Mason School of Business, William & Mary · Draft policy brief, June 2026", size: 20, italics: true, color: "555555" })],
  }),

  P([B("In one sentence: "), R("AI substitutes for a worker when its output is cheap to check, not merely cheap to produce — so what protects a job is not its wage or even its skill, but how hard the work is to verify.")]),

  H1("Summary"),
  bullet([R("U.S. businesses are expected to spend about "), B("$280 billion on AI in 2026"), R(" — less than two cents for every dollar of the $16.1 trillion they pay employees. But the average hides the story: the median firm spends $137 per employee per year, while the most aggressive 1% of firms spend about $89,000 — nearly a second average salary per employee.")]),
  bullet([R("The fair cost comparison is not “AI versus a person” but “"), B("AI plus a person who checks everything"), R(", versus a person.” On the one task we can measure end to end — GDPval’s average professional deliverable — checked AI is at or just past that break-even today, provided the checker is paid roughly what the performer is. The advantage shrinks as work gets harder to check and disappears when verification falls to higher-paid seniors.")]),
  bullet([R("The price of AI is not what limits replacement — computing costs fall roughly tenfold every year. The binding cost is "), B("human checking time"), R(". The rule that follows: a task shifts to AI when AI’s success rate exceeds the task’s “checking ratio” — the time it takes to verify the work divided by the time it takes to do it.")]),
  bullet([R("Checking costs shape "), B("who is affected first"), R(". Entry-level work is, almost by definition, work a supervisor can cheaply check — so the model implies it is automated first, but only when its verifier is not too costly. The footprint so far is mixed: firm-level payroll data show a roughly 16% relative employment decline for 22-to-25-year-olds in the most AI-exposed occupations,"), FN(9), R(" while public aggregate data show a smaller softening, confounded with the broader white-collar slowdown, and overall young employment has grown.")]),
  bullet([R("The quantity that would actually predict all this — the "), B("checking ratio, task by task"), R(" — is measured by no public dataset. Building it should be the priority for anyone trying to anticipate AI’s labor-market effects rather than diagnose them after the fact.")]),

  H1("1. Two cents on the dollar — and why that number misleads"),
  P([R("Start with what public data can now tell us. The Bureau of Economic Analysis puts total compensation of U.S. employees at "), B("$16.08 trillion"), R(" a year."), FN(1), R(" The Atlanta Fed’s survey of CFOs implies U.S. businesses will spend roughly "), B("$280 billion"), R(" on AI in 2026 — about $2,068 per employee."), FN(2), R(" That is "), B("1.7% of payroll"), R(". The Census Bureau finds only "), B("20.6%"), R(" of businesses use AI at all."), FN(3)]),
  P([R("Underneath, the distribution is extreme. Card-transaction data covering 70,000 firms shows the "), B("median"), R(" firm spends $137 per employee per year on AI — a rounding error — while the top 1% spend $89,000 per employee, close to a full average worker’s compensation."), FN(4), R(" Globally, corporate AI investment more than doubled in one year, from $219 billion in 2024 to $490 billion in 2025."), FN(5)]),
  t1,
  new Paragraph({ spacing: { before: 60, after: 200 }, children: [new TextRun({ text: "Table 1. The state of business AI spending, from public sources, June 2026.", size: 18, italics: true, color: "555555" })] }),
  P([R("A tempting conclusion — “only 2% of payroll, so the disruption talk is overblown” — gets the economics backwards. "), B("Spending measures adoption, not advantage."), R(" Cheap things show up as small budget lines precisely because they are cheap. The question that matters for jobs is the unit cost: for a given piece of work, done to a professional standard, which is cheaper — the person or the machine?")]),

  H1("2. The fair comparison: a task, fully checked"),
  P([R("In 2025, OpenAI published an unusually useful benchmark called GDPval: 1,320 real work products — legal memos, financial analyses, engineering documents — drawn from 44 occupations, each created both by experienced professionals and by AI, then graded blind by other experts."), FN(6), R(" Three of its measurements matter here. Professionals took "), B("6.7 hours"), R(" ($361) to produce the average deliverable. AI produced its attempt roughly 100 times faster and cheaper. And — crucially — an expert needed "), B("1.8 hours"), R(" ($86) to thoroughly review one output.")]),
  P([R("That last number is the hinge of this brief. AI sometimes fails, and it does not reliably know when it has failed, so the honest cost of “AI doing the work” includes a qualified human reviewing every output and sending failures back. How the comparison comes out depends on two things the benchmark also pins down: how often AI succeeds, and who does the checking. With AI succeeding on roughly two-thirds of attempts — its 2025–26 trajectory — and a checker paid about what the performer earns, the checked-AI cost of the average task is on the order of "), B("$135 against $361"), R(" for the human."), FN(10), R(" Raise the checker’s wage to a senior’s, or move to harder-to-check work, and that gap narrows or closes.")]),
  P([R("The arithmetic compresses into a rule of thumb. Computing costs keep falling toward zero, and wages appear on both sides of the comparison — the worker’s and the checker’s — so when the two are paid alike they largely cancel. What remains is a race between two numbers:")]),
  P([B("A task shifts to AI when AI’s success rate exceeds the task’s checking ratio — the time needed to verify the work, divided by the time needed to do it.")], { align: AlignmentType.CENTER }),
  P([R("A draft email has a checking ratio near zero — reading it takes seconds — so it crossed early, when AI was far less reliable. A strategic recommendation has a checking ratio near one: properly verifying it means largely redoing it, so it crosses late and barely pays even then. The checking ratio also sets a "), B("hard ceiling on the saving"), R(": an employer can never save more on a task than the share of it that is not checking, so a task that is half checking caps out near a 50% saving even with flawless AI — and a task checked as slowly as it is done cannot pay at all.")]),

  H1("3. An ordering, not a calendar"),
  P([R("The checking ratio orders tasks by when they cross, even if it does not, by itself, date the crossings. Work that is quick to verify relative to doing it — routine replies, first drafts, boilerplate code — crosses earliest, often while AI is still unreliable, because even a modest success rate clears a low bar. Work that is expensive to verify — original analysis, strategic judgment, anything where checking means redoing — crosses last, if at all. The ordering runs by how hard the work is to check, not by how well it is paid.")]),
  P([R("Two public trends move tasks along this ordering: AI reliability is rising — GDPval’s expert-level win-or-tie rate went from 12% in 2024 to 47.6% in late 2025 — and the price of a given capability is falling about tenfold a year."), FN(7), R(" We do not attach calendar dates to individual tasks, because the per-task checking ratios that would require are measured by no public dataset (Section 6 returns to this). What the public data do support is a single calibrated anchor and the frontier around it.")]),
  new Paragraph({
    spacing: { after: 80 }, alignment: AlignmentType.CENTER,
    children: [new ImageRun({ type: "png", data: fs.readFileSync("paper/figure_frontier.png"),
      transformation: { width: 504, height: 333 },
      altText: { title: "Break-even frontier", description: "Reliability needed for AI-with-verification to beat human work, as a function of the checking ratio, for several checker-to-performer wage ratios", name: "frontier" } })],
  }),
  new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Figure 1. The break-even frontier. AI with verification beats human work above each line; the line’s slope is the checker’s wage relative to the performer’s. The shaded band marks the average measurable task’s checking ratio (≈ 0.24–0.27). What aggregate data identify is this frontier — not a date.", size: 18, italics: true, color: "555555" })] }),
  P([R("The anchor: GDPval’s average deliverable takes 404 minutes to produce and 109 minutes to review — a checking ratio of about 0.25. That places the average measurable knowledge task at or just past break-even today when the checker is paid like the performer, and several years short of it when verification is done by workers paid two to three times as much. OpenAI’s own GDPval analysis points the same way: it found an AI-drafts, expert-reviews workflow about 1.6 times cheaper than unaided experts in late 2025."), FN(8), R(" These are aggregate calibrations, not measurements of any single job, and they say nothing about tasks whose checking ratios we cannot yet see.")]),

  H1("4. Who feels it first — and why salary is an unreliable shield"),
  P([R("Why might young workers be the first margin? Because of a quiet fact about how organizations work: "), B("a manager can only delegate work she can cheaply check"), R(". The tasks firms hand to junior employees are, by construction, the low-checking-ratio tasks — which is exactly where AI crosses first. On this logic AI does not compete with the workforce evenly; it climbs the same ladder every career climbs, from the bottom rung. Senior work, meanwhile, shifts toward reviewing AI output — checking becomes the job.")]),
  P([R("There is a condition, and it matters. If the work juniors do is cheap to check but the seniors who would verify the AI are far more expensive, the wage gap can delay or even block automation of the junior rung. The entry-level effect is a "), B("tendency, not a law"), R(" — which is why the descriptive evidence is mixed rather than decisive.")]),
  P([R("A second implication runs against the usual intuition. Because wages raise the cost of the human "), R("and", { italics: true }), R(" the cost of the human checker, they largely cancel — but only when the two are paid alike. That is a knife-edge: when verification falls to higher-paid seniors, the wage gap re-enters and can shield a task. So salary is an "), B("unreliable shield"), R(". The durable shields are different: work that is genuinely hard to verify, work where an error is catastrophic enough that no one will run it unchecked, and work where a human must own the consequences — signatures, custody, accountability.")]),
  P([R("This gives content to a much-cited assumption — that only about a quarter of AI-exposed work is currently worth automating."), FN(11), R(" In the best-known macro model that share is a parameter. The checking ratio is the quantity behind it: the share worth automating is the share of tasks whose checking ratio AI’s reliability has cleared, and it is capped, because no task can yield a saving larger than its non-checking share.")]),

  H1("5. What policymakers should do"),
  numbered([B("Measure dollars, not just adoption. "), R("The Census Bureau asks 1.2 million businesses whether they use AI, but no official survey asks how much they spend. Adding a dollar question to the Business Trends and Outlook Survey, and building the AI satellite account proposed by Brookings, would cost little and would replace this brief’s triangulation with real national statistics. Researchers should be able to study AI spending and payroll side by side in the Census research data centers."), FN(12)]),
  numbered([B("Protect the bottom rung of the career ladder. "), R("Entry-level work is where substitution hits first — but entry-level work is also how experts get made. If firms stop buying junior labor, the future supply of senior judgment dries up. Policy levers: apprenticeship and first-job incentives that explicitly pay for the training externality firms no longer capture; redesign of entry roles around supervising and checking AI rather than producing first drafts; and real-time monitoring of young-worker hiring in exposed occupations as an early-warning indicator.")]),
  numbered([B("Teach checking, not just doing. "), R("The durable human skills are the high-checking-ratio ones: framing problems, auditing answers, judging quality, owning outcomes. Education systems still mostly grade students on producing first drafts — the exact thing whose price is collapsing. Verification literacy — how to interrogate an AI output, estimate what an error would cost, and decide what deserves scrutiny — should be as basic as spreadsheet literacy became in the 1990s.")]),
  numbered([B("Measure the checking ratio. "), R("The one quantity that would turn this framework into a forecast — how long it takes to verify each kind of work relative to doing it — is collected by no statistical agency. Timed verification studies, a question added to existing employer surveys, and access to firm microdata would let researchers estimate it occupation by occupation, and watch the frontier advance in closer to real time rather than reconstruct it after displacement appears in unemployment claims.")]),
  numbered([B("Read the spending numbers correctly. "), R("Low aggregate AI spending does not mean low impact — it is exactly what a recent, very cheap technology looks like in its adoption lag. And high spending does not mean replacement: most firm AI spending today buys augmentation of workers who remain employed. The statistic worth building is neither of these, but the share of payroll-equivalent work being absorbed per dollar of AI spending.")]),

  H1("6. What this analysis cannot see"),
  P([R("These are calibrated estimates from public data, not measurements of any individual workplace. Reliability is measured on benchmark tasks, which are cleaner than real work. Checking time is proxied by expert grading time. Two real costs are not priced at all — the organizational cost of integrating AI into workflows, and the risk cost of errors in high-stakes settings — and their size is visible in the data as the gap between a unit-cost advantage on the average measurable task and a 20.6% adoption rate. The deepest gap is that no public dataset connects AI spending and payroll at the level of the individual firm. Until one exists, every analysis of this question — including this one — is an approximation built from surveys, benchmarks, and card receipts.")]),
  P([R("All figures in this brief reproduce from public sources with a single command; data files, source documentation, and the formal model behind the frontier are available from the author.")], { after: 0 }),
];

const doc = new Document({
  styles: {
    default: { document: { run: { font: "Arial", size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 28, bold: true, font: "Arial", color: "0F4D3C" },
        paragraph: { spacing: { before: 280, after: 160 }, outlineLevel: 0 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
      { reference: "recs", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    ],
  },
  footnotes,
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({
      alignment: AlignmentType.CENTER,
      children: [new TextRun({ text: "The Checking Cost · draft June 2026 · page ", size: 18, color: "777777" }),
                 new TextRun({ children: [PageNumber.CURRENT], size: 18, color: "777777" })],
    })] }) },
    children,
  }],
});

Packer.toBuffer(doc).then(b => { fs.writeFileSync("The_Checking_Cost_policy_brief.docx", b); console.log("written"); });
