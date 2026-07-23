#	Category	Use Case	Description / Scope	Example User Query	Volume Est.	Build Effort	Handoff?	Primary KPI	Owner	Status
SALES — CORE										
1	Sales — Core	Goal-specific plan pitch	Since goal is known, open with Plus/Iconic value proposition mapped to THEIR exam: educators, batch count, test series, syllabus coverage. All content pre-built per goal in KB.	"What do I get with Plus for NEET?"	High	Medium	Optional	Plan-page CTR from bot		Not started
2	Sales — Core	Plus vs Iconic comparison	Scripted side-by-side comparison table, pre-written per goal (mentorship, printed notes, etc. differ by exam).	"Difference between Plus and Iconic?"	High	Low	Optional	Comparison→checkout rate		Not started
3	Sales — Core	Pricing & duration options	Goal-specific pricing menu: 1/3/6/12/24-month options with per-month math ("₹X/month"). Pulled from pricing API, presented via scripted templates.	"Price of 12-month Plus for SSC?"	High	Medium	No	Pricing-view→checkout rate		Not started
4	Sales — Core	Active offers & coupons	Surface current goal-applicable discounts, referral codes, sale events from offers API through scripted flow.	"Any discount going on?"	High	Medium	No	Coupon redemption rate		Not started
5	Sales — Core	Scholarship test funnel	End-to-end scripted funnel: what it is → register → test date reminders → result → discount redemption. Fully KB-driven per goal.	"How to get scholarship discount?"	High	Medium	No	Scholarship registrations & redemptions		Not started
6	Sales — Core	EMI & payment options	Scripted explainer of EMI/UPI/card options with goal-specific price examples ("₹999/month on EMI").	"Can I pay monthly?"	Medium	Low	No	EMI checkout starts		Not started
7	Sales — Core	Demo / trial routing	Route to free special classes BY PLUS EDUCATORS of their goal as "taste of Plus" — scripted, uses free-content catalog.	"Can I try before buying?"	Medium	Medium	No	Trial→paid conversion		Not started
8	Sales — Core	Refund policy assurance	Scripted refund/cancellation policy explainer used as trust-builder at point of purchase hesitation.	"What if I want to cancel later?"	Medium	Low	No	Objection→checkout recovery		Not started
SALES — OBJECTION HANDLING										
9	Sales — Objection Handling	"Is it worth it for my exam?"	Pre-written per-goal proof pack: top educator lineup, selection numbers/toppers, syllabus completion promise, test series count. No AI — curated content per goal.	"Why should I buy Plus for GATE?"	High	Medium	Optional	Objection-flow conversion		Not started
10	Sales — Objection Handling	"Too expensive"	Scripted branch: per-day cost framing, EMI option, scholarship test, upcoming sale alerts, shorter-duration plan.	"5000 is too much for me"	High	Low	Optional	Price-objection recovery rate		Not started
11	Sales — Objection Handling	"Free content is enough for me"	Scripted gap-framing per goal: what free lacks (structured batches, full syllabus, test series with rank, doubt support, printed notes).	"I can prepare with free classes"	Medium	Low	Optional	Objection-flow conversion		Not started
13	Sales — Objection Handling	"Will ask parents / decide later"	Scripted follow-up capture: shareable plan summary link + schedule a reminder + optional parent callback.	"I need to ask my father"	Medium	Medium	Scheduled	Follow-up→sale rate		Not started
SALES — LEAD & HANDOFF										
14	Sales — Lead & Handoff	Intent scoring from chat	Tag every conversation with intent signals (viewed pricing, asked offers, price objection) — rule-based, no AI needed.	(background)	High	Medium	No	Qualified leads/day		Not started
15	Sales — Lead & Handoff	Callback scheduling	User-chosen time slot for counselor call, replacing cold calls. Scripted slot-picker flow; context passed to CRM.	"Call me after 7pm"	Medium	Medium	Scheduled	Callback-to-sale rate		Not started
16	Sales — Lead & Handoff	Warm transfer to counselor	Live handoff for "want to buy now" users with full chat transcript + goal + objection history attached.	"I want to buy but have a question"	Medium	Medium	Yes	Transfer conversion rate		Not started
17	Sales — Lead & Handoff	Abandoned checkout recovery	If user reached checkout via bot but didn't pay, scripted follow-up message with help + offer.	(bot-initiated)	Medium	Medium	No	Checkout recovery rate		Not started
18	Sales — Lead & Handoff	Sales call opt-out	Scripted opt-out from promo calls — protects brand, reduces uninstalls, keeps remaining leads cleaner.	"Stop calling me"	Medium	Low	No	DND complaint reduction		Not started
EXAM INFO (GOAL-AWARE)										
19	Exam Info (Goal-aware)	Exam dates & notifications	Since goal is known, answer directly without asking exam name. Curated per-goal KB updated by content team.	"When is the exam?"	High	Medium	No	Resolution rate		Not started
20	Exam Info (Goal-aware)	Eligibility & attempts	Goal-specific eligibility, age, attempt rules from curated KB. Category-based branches (Gen/OBC/SC-ST) as scripted follow-ups.	"How many attempts do I have?"	High	Low	No	Resolution rate		Not started
21	Exam Info (Goal-aware)	Pattern, syllabus & marking	Scripted per-goal pattern/syllabus breakdowns with downloadable KB PDFs.	"What is the paper pattern?"	High	Low	No	Resolution rate		Not started
22	Exam Info (Goal-aware)	Cutoffs & previous trends	Curated previous-year cutoff tables per goal, maintained yearly in KB.	"Last year cutoff?"	Medium	Medium	No	Resolution rate		Not started
23	Exam Info (Goal-aware)	Preparation FAQ bank	Top 50–100 strategy FAQs per goal, pre-written by academic team (booklist, months needed, subject order). Menu-driven + keyword matched — no AI.	"Can I crack it in 6 months?"	Medium	Medium	No	FAQ resolution rate		Not started
CONTENT DISCOVERY (FUNNEL)										
24	Content Discovery (Funnel)	Today's free classes for goal	Auto-filtered by goal — one-tap schedule of today/upcoming free classes. Catalog lookup, scripted presentation.	"Any free class today?"	High	Medium	No	Class attendance from bot		Not started
25	Content Discovery (Funnel)	Free tests & quizzes for goal	Surface free mock tests / daily quiz for their goal via catalog lookup.	"Free mock test?"	High	Low	No	Test attempts from bot		Not started
26	Content Discovery (Funnel)	Notes & PDF retrieval	Find notes/slides of attended free classes. Scripted lookup.	"Notes from yesterday's class?"	High	Low	No	Deflection rate		Not started
27	Content Discovery (Funnel)	Topic search in free content	Keyword search over free catalog for their goal (search API, not AI).	"Videos on Polity?"	High	Medium	No	Search-to-watch rate		Not started
28	Content Discovery (Funnel)	Educator discovery	Recommend goal + language matched educators to follow (rule-based ranking).	"Best teacher for Physics?"	Medium	Medium	No	Educator follow rate		Not started
ACCOUNT & TECH										
29	Account & Tech	Login / OTP issues	Scripted troubleshooting tree + backend resend action. Escalate ticket if unresolved.	"Not getting OTP"	Very High	Low	If unresolved	Containment rate		Not started
30	Account & Tech	Contact detail change	Scripted verify-and-change flow for phone/email.	"Change my number"	High	Medium	If verification fails	Containment rate		Not started
31	Account & Tech	Goal switching	Scripted goal-change flow (bot context updates with new goal).	"Switch from JEE to NEET"	Medium	Low	No	Containment rate		Not started
32	Account & Tech	Playback / buffering issues	Diagnostic tree: connection check → quality setting → cache → app version → ticket.	"Class keeps buffering"	Very High	Medium	If unresolved	Containment rate		Not started
33	Account & Tech	App crash / update issues	Scripted diagnostic per OS/version from KB.	"App crashes on opening"	High	Medium	If unresolved	Containment rate		Not started
34	Account & Tech	Notification / reminder issues	Scripted permission + settings walkthrough per device.	"Not getting class reminders"	Medium	Low	No	Containment rate		Not started
35	Account & Tech	Download issues	Scripted troubleshooting for notes/PDF downloads.	"PDF not downloading"	Medium	Low	If unresolved	Containment rate		Not started
36	Account & Tech	Account deletion & data requests	Scripted compliance flow → ticket.	"Delete my account"	Low	Low	Yes	SLA compliance		Not started
PAYMENTS										
37	Payments	Payment failed / money deducted	Transaction status lookup + auto-refund timeline via scripted flow. Critical: a failed payment is a HOT lead — follow up.	"Money deducted, no subscription"	High	Medium	If unresolved	Payment recovery rate		Not started
38	Payments	Coupon not applying	Scripted validation: expiry, goal-applicability, min-cart checks via offers API.	"Code not working"	Medium	Low	If unresolved	Checkout recovery rate		Not started
39	Payments	Checkout troubleshooting	Scripted UPI/card/netbanking failure guides + retry prompts.	"UPI keeps failing"	Medium	Medium	If unresolved	Payment recovery rate		Not started
40	Payments	Invoice / receipt requests	Automated invoice resend via backend action.	"Need my invoice"	Low	Low	No	Containment rate		Not started
PROACTIVE (RULE-BASED)										
41	Proactive (Rule-based)	Exam countdown nudges	Rule: X days to exam → scripted message with crash course / test series pitch for their goal.	(bot-initiated)	High	Medium	No	Nudge→checkout rate		Not started
42	Proactive (Rule-based)	Sale event alerts	Notify goal-relevant flash sales / price drops via scripted templates.	(bot-initiated)	High	Low	No	Alert→purchase rate		Not started
43	Proactive (Rule-based)	Post-demo-class follow-up	Rule: attended free class by Plus educator → scripted "liked it? full batch" message.	(bot-initiated)	High	Medium	No	Demo follow-up conversion		Not started
44	Proactive (Rule-based)	Scholarship result follow-up	Rule: scholarship test taken → result + discount redemption push with expiry.	(bot-initiated)	Medium	Low	No	Redemption rate		Not started
45	Proactive (Rule-based)	High-engagement free user pitch	Rule: watched N+ free classes in 7 days → "you're serious about [goal]" plan pitch.	(bot-initiated)	Medium	Medium	No	Trigger→conversion rate		Not started
46	Proactive (Rule-based)	Dormant user reactivation	Rule: inactive 14+ days → free class schedule + exam countdown for their goal.	(bot-initiated)	High	Medium	No	Resurrection rate		Not started
TRUST & FEEDBACK										
47	Trust & Feedback	Policy explanations	Refund, cancellation, T&C from KB — scripted.	"Refund policy?"	Medium	Low	No	Deflection rate		Not started
48	Trust & Feedback	Complaint & ticket tracking	Register complaint / check status via backend lookup.	"Status of my complaint?"	Medium	Medium	If escalated	Ticket containment		Not started
49	Trust & Feedback	Notification preference management	Scripted opt-in/opt-out of promo notifications.	"Too many notifications"	Medium	Low	No	Uninstall reduction		Not started
50	Trust & Feedback	Bot CSAT survey	1-tap rating after resolved conversations.	(bot-initiated)	High	Low	No	Bot CSAT score		Not started
51	Trust & Feedback	Unanswered-query capture	Log every query the KB couldn't answer → weekly KB expansion. THE engine that keeps a no-AI bot improving.	(background)	High	Low	No	KB coverage % (weekly)		Not started