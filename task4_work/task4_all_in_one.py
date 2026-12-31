"""Task 4 - All-in-one: BoW retrieval + regex entities + assistant + interactive demo.
Run this single file (press the play button in VS Code). No other files needed.
Chunks (teaching SOP + condensed Handtmann VF 608/610 manual) are embedded below.
Voice (STT/TTS) code is included at the bottom of the helpers but is optional."""
import csv, re, json
from collections import Counter

# ===================== CHUNKS =====================
CHUNKS = [
 {
  "id": "SOP-01",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "1. Purpose and Scope",
  "title": "Purpose, scope and limitations",
  "keywords": "maintenance risk escalation monitoring policy procedure model evidence",
  "failure_code": "GENERAL",
  "text": "This teaching Standard Operating Procedure (SOP) supports the AI predictive-maintenance assignment. It defines a consistent workflow for interpreting machine-condition information, prioritising maintenance, escalating abnormal conditions and answering technician questions. It is an educational simulation and is not an OEM manual or a substitute for a real factory safety procedure. In a real deployment, site-specific lockout/tagout rules, manufacturer limits, authorised-person requirements and local safety regulations always take precedence."
 },
 {
  "id": "SOP-02",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "2. Data Review",
  "title": "Required machine-condition information",
  "keywords": "maintenance risk escalation monitoring policy procedure model evidence",
  "failure_code": "GENERAL",
  "text": "Before a maintenance decision is made, verify the product type and the available operating measurements: air temperature, process temperature, rotational speed, torque and tool wear. Confirm units before analysis. The trained model predicts an operating class such as Normal, TWF, HDF, PWF or OSF and may also provide class confidence. The technician should review the sensor values together with the retrieved SOP evidence. Missing, implausible or inconsistent readings must be flagged for data-quality review rather than silently replaced during live decision making."
 },
 {
  "id": "SOP-03",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "3. Risk Levels",
  "title": "Model output interpretation",
  "keywords": "prediction class confidence normal TWF HDF PWF OSF maintenance evidence",
  "failure_code": "GENERAL",
  "text": "Interpret the model output as decision support. A Normal prediction indicates that the current operating pattern is most similar to the normal class learned during training. A fault-class prediction such as TWF, HDF, PWF or OSF identifies the class selected by the model from the available measurements. Review the class confidence, sensor values and retrieved maintenance evidence before taking action. A prediction does not replace authorised maintenance judgement or site safety procedures."
 },
 {
  "id": "SOP-04",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "4. General Workflow",
  "title": "Predictive-maintenance response workflow",
  "keywords": "maintenance workflow model prediction fault class RAG evidence logging",
  "failure_code": "GENERAL",
  "text": "Use the following workflow: validate the input data; calculate the two-stage model output; review Stage 1 abnormal probability and, when abnormality is confirmed, the Stage 2 predicted fault type; retrieve the most relevant maintenance evidence using Bag-of-Words similarity; generate a concise answer using only the retrieved evidence; verify the generated answer against the retrieved evidence before presenting it; communicate the recommended action and evidence; record the decision in the maintenance log; and arrange follow-up. A model prediction is decision support, not an automatic authority to bypass safety controls or maintenance approval."
 },
 {
  "id": "SOP-05",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "5. Tool Wear Failure",
  "title": "Tool wear warning and inspection",
  "keywords": "tool wear tool replacement wear minutes TWF",
  "failure_code": "TWF",
  "text": "Tool Wear Failure (TWF) is associated with high accumulated tool wear. When tool wear approaches the upper operating region, inspect the cutting tool or wear component, verify its condition and confirm that the recorded wear value is plausible. For a medium-risk condition, plan replacement at the next safe maintenance opportunity and increase inspection frequency. Do not reset the wear counter unless the tool has actually been replaced or the maintenance record has been corrected."
 },
 {
  "id": "SOP-06",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "5. Tool Wear Failure",
  "title": "High-risk TWF response",
  "keywords": "tool wear tool replacement wear minutes TWF",
  "failure_code": "TWF",
  "text": "If the system reports a high-confidence fault prediction together with very high tool wear, classify the case as urgent maintenance. The machine should not continue solely because other sensor values appear normal. Escalate the case to the maintenance supervisor, verify the physical tool condition, replace the tool when required by the approved procedure, and document the replacement time, machine/product ID and technician action."
 },
 {
  "id": "SOP-07",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "6. Heat Dissipation Failure",
  "title": "Heat dissipation indicators",
  "keywords": "heat dissipation cooling temperature difference rpm HDF overheating",
  "failure_code": "HDF",
  "text": "Heat Dissipation Failure (HDF) is associated with inadequate thermal difference between process and air temperature combined with low rotational speed. A small process-to-air temperature difference can indicate insufficient heat removal. When this pattern is detected, verify temperature sensors, airflow or cooling path, ventilation condition and rotational-speed reading. Compare readings over time before concluding that a sensor fault and a real thermal problem are the same event."
 },
 {
  "id": "SOP-08",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "6. Heat Dissipation Failure",
  "title": "HDF response and escalation",
  "keywords": "heat dissipation cooling temperature difference rpm HDF overheating",
  "failure_code": "HDF",
  "text": "For suspected HDF, reduce operational risk according to the authorised operating procedure and request inspection of cooling, ventilation and relevant temperature sensors. High-risk thermal conditions require prompt escalation to the maintenance lead. The technician should record air temperature, process temperature, calculated temperature difference, rotational speed and any visible cooling obstruction so that the evidence can be reviewed after the event."
 },
 {
  "id": "SOP-09",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "7. Power Failure",
  "title": "Power-condition interpretation",
  "keywords": "power torque rotational speed rpm drive load PWF",
  "failure_code": "PWF",
  "text": "Power Failure (PWF) can be associated with an abnormal combination of torque and rotational speed that produces unusually low or high mechanical power. When the calculated power lies outside the expected operating band, verify torque and speed measurements and check for mechanical loading, drive or process abnormalities. Do not infer an electrical power-supply fault from the PWF label alone; in the AI4I case it represents abnormal process power derived from torque and speed."
 },
 {
  "id": "SOP-10",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "7. Power Failure",
  "title": "PWF response",
  "keywords": "power torque rotational speed rpm drive load PWF",
  "failure_code": "PWF",
  "text": "A high-risk PWF pattern requires immediate engineering review because extreme torque-speed combinations can indicate severe operating stress. Escalate to the maintenance supervisor, inspect the drive and mechanical load, and confirm that the machine is not being operated outside its approved envelope. Record calculated power, torque, speed, model confidence and the final maintenance action."
 },
 {
  "id": "SOP-11",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "8. Overstrain Failure",
  "title": "Overstrain indicators",
  "keywords": "overstrain torque tool wear product type strain OSF",
  "failure_code": "OSF",
  "text": "Overstrain Failure (OSF) is associated with the combined effect of tool wear and torque, with the acceptable strain threshold depending on product type. When the tool-wear-by-torque indicator becomes high, inspect both the tool condition and the mechanical load. A single moderate value may become significant when combined with another high value, which is why engineered interaction features can be useful to the predictive model."
 },
 {
  "id": "SOP-12",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "8. Overstrain Failure",
  "title": "OSF response",
  "keywords": "overstrain torque tool wear product type strain OSF",
  "failure_code": "OSF",
  "text": "For medium OSF risk, schedule inspection of the tool and process load and review whether the selected product operating conditions are appropriate. For high OSF risk, escalate to maintenance supervision and avoid continuing an overloaded condition without authorised review. Document product type, torque, tool wear, calculated strain indicator and any corrective change made to the process."
 },
 {
  "id": "SOP-13",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "9. Random/Uncertain Failure",
  "title": "Uncertain or random failure handling",
  "keywords": "random uncertain failure root cause RNF",
  "failure_code": "RNF",
  "text": "Random Failure (RNF) cannot be reliably inferred from the measured operating variables alone. If the machine fails but no known TWF, HDF, PWF or OSF pattern is supported by the evidence, classify the mechanism as uncertain and perform a broader diagnostic investigation. Do not force every abnormal event into a known category. Preserve sensor history, operator observations and maintenance findings for later root-cause analysis."
 },
 {
  "id": "SOP-14",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "10. Escalation",
  "title": "Escalation matrix",
  "keywords": "maintenance risk escalation monitoring policy procedure model evidence",
  "failure_code": "GENERAL",
  "text": "Low risk: continue monitoring and document the result when required. Medium risk: create or update a maintenance work item, schedule inspection and increase monitoring. High risk: notify the responsible maintenance lead promptly and follow the site procedure for safe shutdown, isolation or controlled continuation. Any condition involving immediate danger to people overrides the AI risk score and must follow the site emergency and safety process."
 },
 {
  "id": "SOP-15",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "11. Model Confidence",
  "title": "Using prediction confidence responsibly",
  "keywords": "maintenance risk escalation monitoring policy procedure model evidence",
  "failure_code": "GENERAL",
  "text": "Failure probability should be treated as supporting evidence rather than certainty. A high probability with strong sensor evidence supports escalation, while a low probability does not prove that failure is impossible. False positives can create unnecessary work and false negatives can miss failures. For this reason, evaluate precision, recall, F1 and precision-recall performance, review confusion matrices and monitor model performance after deployment."
 },
 {
  "id": "SOP-16",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "12. Data and Model Monitoring",
  "title": "Model life-cycle management",
  "keywords": "maintenance risk escalation monitoring policy procedure model evidence",
  "failure_code": "GENERAL",
  "text": "After deployment, monitor input distributions, missing-value rates, sensor ranges, prediction rates and confirmed failure outcomes. Compare new data with the training distribution to identify drift. Re-evaluate the model when equipment, products, sensors, operating policies or maintenance practices change. Retraining must use versioned data and documented evaluation, and a new model should not replace the approved model until validation is complete."
 },
 {
  "id": "SOP-17",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "13. RAG Guidance",
  "title": "Grounded maintenance Q&A",
  "keywords": "maintenance risk escalation monitoring policy procedure model evidence",
  "failure_code": "GENERAL",
  "text": "The maintenance assistant must answer procedure questions from retrieved SOP evidence. It should display or log the most relevant section titles and similarity scores. If retrieval confidence is low, the assistant should say that the policy evidence is insufficient and ask the user to refine the question or consult an authorised supervisor. The assistant must not invent a maintenance limit, shutdown instruction or safety rule that is absent from the retrieved policy."
 },
 {
  "id": "SOP-18",
  "source": "Teaching Maintenance SOP for Predictive Maintenance",
  "section": "14. Documentation",
  "title": "Audit trail and handover",
  "keywords": "maintenance risk escalation monitoring policy procedure model evidence",
  "failure_code": "GENERAL",
  "text": "For each significant event, record machine/product ID, timestamp, input values, model version, predicted probability, inferred mechanism, risk level, retrieved SOP section, recommended action and technician disposition. The audit trail supports troubleshooting, model validation and maintenance handover. Personal data should not be added unless it is genuinely required by the organisation and handled according to applicable policy."
 },
 {
  "id": "OEM-01",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "2.2 Proper use",
  "title": "Intended use and limits",
  "keywords": "intended use food product 90 C ambient 5 20 explosive atmosphere",
  "failure_code": "GENERAL",
  "text": "VF 608/610 vacuum filling machines are for filling, portioning and linking foodstuffs in commercial use. The product must be plastically mouldable, neither flammable nor explosive, and at most 90 C. Ambient temperature should be 5 to 20 C. Do not use in explosive atmospheres. Other use is improper use."
 },
 {
  "id": "OEM-02",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "2.1 Basic safety precautions",
  "title": "Basic safety rules",
  "keywords": "safety electrician disconnect mains cable fire extinguisher modification",
  "failure_code": "GENERAL",
  "text": "Electrical work only by qualified electricians. Disconnect the machine from mains before cleaning and maintenance. Stop work if cables are damaged and replace them. Use CO2 or foam extinguishers, never water. No structural changes without written consent of the manufacturer. Use original spare parts only."
 },
 {
  "id": "OEM-03",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "2.4 Danger spots",
  "title": "Crushing, rotating and burn hazards",
  "keywords": "crushing swivel housing hopper hot burns both hands rotating",
  "failure_code": "GENERAL",
  "text": "Use both hands to open or close the swivel housing to avoid crushing. Do not reach into the filling hopper from above. Machine parts touching hot product can cause burns, so wear protective equipment. The operator stands only on the floor or the folded-down step, never on the machine frame."
 },
 {
  "id": "OEM-04",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "7.3 Check safety equipment",
  "title": "Daily check of safety switches",
  "keywords": "safety switch S1 S2 S3 hopper top swivel housing step auger stop error message daily check",
  "failure_code": "GENERAL",
  "text": "Check protective devices daily. Opening the hopper top (max 35+5 mm gap for 60/100 L hoppers) must stop the auger with message S1 Close top of the hopper. Opening the swivel housing (max 22 mm gap) must stop the auger with message S2. Folding the step down must stop it with message S3. If a protective device fails, stop and notify responsible personnel; never bypass it."
 },
 {
  "id": "OEM-05",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "7.1 Switching on and off",
  "title": "Switching the machine on and off",
  "keywords": "main switch on off button software malfunction shut down service",
  "failure_code": "GENERAL",
  "text": "Switch on: main switch to 1, then press ON. Switch off: press OFF, then main switch to 0. If the software or machine malfunctions, shut the machine down immediately and request service because drives and actuators may be controlled incorrectly."
 },
 {
  "id": "OEM-06",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "3.3 Technical data",
  "title": "VF 608 and VF 610 key data",
  "keywords": "technical data capacity kW pressure bar portions per minute fuse voltage rpm",
  "failure_code": "GENERAL",
  "text": "VF 608: 3 kW, filling capacity 2000 kg/h, up to 300 portions/min (400 with servo linking), product pressure 25 bar filling and 40 bar in portioning/linking. VF 610: 3.5 kW, 3000 kg/h, up to 450 portions/min (500 with servo linking), 35 bar filling and 50 bar in portioning/linking. Weight about 460 kg (VF 608) and 475 kg (VF 610). Noise 70 dB(A)."
 },
 {
  "id": "OEM-07",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "5.3 Auxiliary attachments",
  "title": "Pressure limit and safety valve",
  "keywords": "pressure bar safety valve overpressure auxiliary attachment limit 25 bar",
  "failure_code": "OSF",
  "text": "Auxiliary attachments must be rated for the maximum product pressure of the machine. A filling product safety valve type 71-11 between the outlet and the attachment limits product pressure to 25 +/-5 bar. High filling pressure causes leaking product, clogged vacuum system, poor venting, weight errors and smearing."
 },
 {
  "id": "OEM-08",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "8.1 Filling and portioning problems",
  "title": "Weight inaccuracy, porous product, venting problems",
  "keywords": "weight inaccuracy porous air bubbles venting vacuum low filling speed tube counter arm hopper level",
  "failure_code": "GENERAL",
  "text": "Typical causes and fixes: vacuum too low (increase vacuum); filling speed too high (reduce); filling tube too long or too narrow (use shorter or wider tube); hopper level too low (refill sooner, keep above one third); counter arm missing with firm product (insert it); vacuum channel clogged (clean); swivel housing not locked so upper side plate lifts (lock correctly or adjust lock)."
 },
 {
  "id": "OEM-09",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "8.1 / 8.2 Hot product pump",
  "title": "Product pump or product too hot",
  "keywords": "hot overheating temperature product pump cool ice smearing heat HDF cooling",
  "failure_code": "HDF",
  "text": "If the product pump is too hot, fill it with ice and let it cool to the product temperature; hot product smears and scalded sausage will set, so cool the product and monitor the cutter process. Product that is too cold (not below -4 C) also causes smearing and low capacity. Allow hot parts to cool or wear protective gloves before dismantling."
 },
 {
  "id": "OEM-10",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "12.5 Functional safety information",
  "title": "Control cabinet temperature and ventilation",
  "keywords": "control cabinet temperature 5 55 C humidity ventilation fan separating cassette cover closed overheating HDF",
  "failure_code": "HDF",
  "text": "Inside the control cabinet the temperature must stay between 5 and 55 C with 5 to 80 percent non-condensing humidity, and mains voltage within +/-10 percent of nominal. Keep all covers closed and seals intact. After cleaning, refit the separating cassette and do not reach into the fan behind it."
 },
 {
  "id": "OEM-11",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "8.2 Troubleshooting",
  "title": "Drive motor not running",
  "keywords": "drive motor not running fuse installation side pressure regulation cylinder PWF power",
  "failure_code": "PWF",
  "text": "If the drive motor is not running, check for a faulty fuse on the installation side and replace it. With a pressure regulation cylinder on an auxiliary machine, the working pressure may be set too low; raise the working pressure as described in the cylinder manual. Electrical work must be done by qualified electricians."
 },
 {
  "id": "OEM-12",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "6.10 Set-up mode",
  "title": "Servo motor overload and set-up mode",
  "keywords": "servo motor overload set-up mode start by hand torque drive load PWF",
  "failure_code": "PWF",
  "text": "Set-up mode must be started by hand if a servo motor was overloaded. Select the Vacuum/Counter menu and press the key for set-up mode. Repeated overloads indicate a problem with load, product consistency or mechanics and should be escalated."
 },
 {
  "id": "OEM-13",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "7.6 Semi-viscous products",
  "title": "Filling drive load above 35 percent",
  "keywords": "filling drive load 35 percent filling tube insert shorter semi-viscous torque PWF OSF",
  "failure_code": "PWF",
  "text": "When filling semi-viscous products, if the Filling drive load shown exceeds 35 percent, select a shorter filling tube insert or shorten the insert. Use distributing inserts and vacuum 100 percent to avoid air bubbles. High drive load with high rpm and torque points to a power or load problem."
 },
 {
  "id": "OEM-14",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "8.1 / 8.2 Wear",
  "title": "Worn product pump parts",
  "keywords": "wear worn pump vane rotor seal replace undersize TWF tool wear minutes",
  "failure_code": "TWF",
  "text": "Undersize or worn product pump parts reduce filling performance and cause weight errors and smearing; replace the pump parts. Check hopper seals, the O-ring on the top plate and the rotor seal for damage and replace if needed. Compression that is too high can be reduced by using blind vanes."
 },
 {
  "id": "OEM-15",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "10.2 Daily maintenance",
  "title": "Daily inspection of seals and cam pushbutton",
  "keywords": "daily maintenance seals O-ring rotor seal cam pushbutton damage check replace TWF",
  "failure_code": "TWF",
  "text": "Daily: inspect the seals in the hopper, the O-ring on the top plate and the rotor seal and replace if damaged. Check that the pushbutton on the cam is fitted and undamaged; if needed order and install it so that the ring sits level with the cam."
 },
 {
  "id": "OEM-16",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "10.3 Maintenance",
  "title": "Periodic maintenance every 2000 hours",
  "keywords": "maintenance 2000 operating hours yearly service trained customer service warranty documentation TWF",
  "failure_code": "TWF",
  "text": "Every 2000 operating hours (about 12 months at 8 h/day, at least once per year) maintenance must be done by trained customer service personnel. All maintenance steps must be documented in the maintenance lists to keep warranty claims."
 },
 {
  "id": "OEM-17",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "9.1.7 Removing meat pump",
  "title": "Jammed pump rotor",
  "keywords": "pump rotor jams removal service force OSF overstrain",
  "failure_code": "OSF",
  "text": "If the pump rotor jams during removal, do not force it; inform Service. Remove the cam, then the vanes with the removal tool, then the rotor with the lifting-out device, and place all parts on the parts trolley."
 },
 {
  "id": "OEM-18",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "7.4.3 Inserting pump parts",
  "title": "Correct pump vane orientation",
  "keywords": "pump vane recess centre rotor damage insertion OSF overstrain",
  "failure_code": "OSF",
  "text": "The recess on each pump vane must face the centre of the pump rotor. If vanes are inserted wrongly the product pump will be damaged. Rub pump parts with edible grease or oil before fitting. Check components for damage before assembly."
 },
 {
  "id": "OEM-19",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "8.2 Troubleshooting",
  "title": "Capacity not reached or compression too high",
  "keywords": "filling capacity not reached feed vacuum channel scraper seal counter arm product cold solid compression blind vane OSF",
  "failure_code": "OSF",
  "text": "If filling capacity is not reached, check product feed to the pump, clean a clogged vacuum channel, check the vacuum slider (VF 620 and larger), insert the counter arm for solid product, make sure the scraper seal is fitted, and soften product that is too cold or solid (not below -4 C). Too high compression: use blind vanes."
 },
 {
  "id": "OEM-20",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "8.2 Troubleshooting",
  "title": "Auger screw not running",
  "keywords": "auger screw not running spring-loaded coupling shaft pinion swivel housing",
  "failure_code": "GENERAL",
  "text": "If the auger screw does not run, the pinion of the spring-loaded coupling shaft in the swivel housing may be stuck. After opening the swivel housing, push the coupling shaft back and forth with a suitable tool."
 },
 {
  "id": "OEM-21",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "8.1 Vacuum system notes",
  "title": "Vacuum pump and water separator",
  "keywords": "vacuum pump motor protection water separator clogged -0.9 bar air atmospheric pressure",
  "failure_code": "GENERAL",
  "text": "The vacuum pump may only run briefly against atmospheric pressure, so stop the machine before the vacuum drops and air is drawn into the pump. Clean the water separator and vacuum pipes if clogged. If the vacuum pump motor protection has tripped, switch it back on. Below -0.9 bar a new or fast product pump can out-pull the vacuum pump."
 },
 {
  "id": "OEM-22",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "7.6.1 Semi-viscous settings",
  "title": "Too much product in water separator",
  "keywords": "semi-viscous water separator vacuum reduce plug spring plate flap air bubbles distributing insert",
  "failure_code": "GENERAL",
  "text": "For VF 608/610 semi-viscous product: if too much product enters the water separator, reduce vacuum (down to 0 percent), fit the plug in the water separator, remove the spring plate and open the flap. For air bubbles use vacuum 100 percent, the semi-viscous cam and a distributing insert."
 },
 {
  "id": "OEM-23",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "6.17 Error memory",
  "title": "Reading error messages",
  "keywords": "error memory status message warning key instruction close swivel housing unexpected random fault",
  "failure_code": "RNF",
  "text": "Warnings and errors are stored in the error memory. Press the error memory key, follow the instruction shown (for example close the swivel housing) and the message disappears. For an unexplained or unrepeatable fault, record the message and operating values and request technical service."
 },
 {
  "id": "OEM-24",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "2.3 Obligations of personnel",
  "title": "Shut down and secure on malfunction",
  "keywords": "malfunction shut down secure repair immediately unexpected random failure escalate service",
  "failure_code": "RNF",
  "text": "In the event of a malfunction, immediately shut down and secure the machine and arrange the repair at once. Damaged machines must be checked by trained customer service before commissioning. If no cause can be found, escalate to the maintenance supervisor and service."
 },
 {
  "id": "OEM-25",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "8.2 Troubleshooting",
  "title": "Emptying the hopper when the machine fails",
  "keywords": "empty filling not possible malfunction switch off disconnect power empty hopper above do not climb",
  "failure_code": "GENERAL",
  "text": "If emptying the hopper through the machine is not possible, switch off and disconnect from power, then empty the hopper from above. Never climb on the machine frame while doing this."
 },
 {
  "id": "OEM-26",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "9.1 Preparing for cleaning",
  "title": "Daily cleaning preparation",
  "keywords": "cleaning daily switch off main switch 0 disconnect cables empty hopper swivel housing cool gloves",
  "failure_code": "GENERAL",
  "text": "Daily cleaning: switch off, main switch to 0, remove connection cables and seal sockets. Open the swivel housing only with an empty hopper. Let hot components cool or wear gloves. Do not pour water into the hopper or pump it through the product pump."
 },
 {
  "id": "OEM-27",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "9.2 / 9.4 Cleaning plan",
  "title": "Cleaning agents and temperatures",
  "keywords": "cleaning alkaline acidic foam 15 minutes rinse 60 C 45 C protein chlorine nitric acid pressure 30 bar disinfect",
  "failure_code": "GENERAL",
  "text": "Use low-pressure foam below 30 bar. Alkaline cleaning daily with about 15 minutes contact time; acidic cleaning once or twice a week against mineral deposits. Rinse water at most 60 C, below 45 C for protein products such as poultry or fish. Avoid nitric acid cleaners. Do not spray control panel, bearings, seals or electrical equipment directly. Dry and spray parts with edible oil."
 },
 {
  "id": "OEM-28",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "10.4 Lubricants",
  "title": "Lubricants and oil",
  "keywords": "lubricant grease oil gearbox ISO VG 100 vacuum pump ISO VG 68 H1 FG-2 litres",
  "failure_code": "GENERAL",
  "text": "Use food-grade NSF H1 lubricants. Special grease FG-2 for lubrication points in the food area. Gearbox oil ISO VG 100, 1.2 litres for the main gear of VF 608/610. Vacuum pump oil ISO VG 68 synthetic, 0.4 litres for the 16 cm3 pump. Store lubricants at 0 to 40 C."
 },
 {
  "id": "OEM-29",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "11 Shut down",
  "title": "Taking the machine out of operation",
  "keywords": "shut down out of operation clean disinfect grease store pump parts cover foil",
  "failure_code": "GENERAL",
  "text": "To take the machine out of operation: main switch to 0, disconnect from mains, clean thoroughly, disinfect, dry and grease the machine and pump parts, store pump parts separately, cover the pump with foil when closing the swivel housing, and cover the hopper or whole machine with foil."
 },
 {
  "id": "OEM-30",
  "source": "Handtmann VF 608/610 Operating Manual (Issue 04/2021), condensed paraphrase",
  "section": "Spare parts list 896599",
  "title": "Wear and spare part references VF 608/610",
  "keywords": "spare parts pump vane 856630 cam 863294 rotor seal 865214 spring plate 890314 rotor 866454 vacuum pump wearing set 862919 wear TWF",
  "failure_code": "TWF",
  "text": "From the VF 608-610 spare parts list (valid from machine no. 17300): pump vane 856630, cam complete 863294, rotor seal 865214 (also 9004144), spring plate complete 890314, pump rotor 10 slots 866454, vacuum pump wearing set 862919, air deoiling service kit 864550. Always confirm part numbers against the machine number."
 }
]

# ===================== RETRIEVAL (rag.py) =====================
"""Task 4 - Bag-of-words retrieval (frequency vectors + dot product) for maintenance chunks."""

STOPWORDS = set("a an the is are was were be to of in on at for and or if it this that with as by from "
                "then than do does what how when which should can i my we you".split())

def stem(t):
    """Very light suffix stripping (design choice, documented): cleaning/cleaned/cleans -> clean."""
    for suf in ("ing", "ed", "es", "s"):
        if len(t) > len(suf) + 3 and t.endswith(suf):
            return t[: -len(suf)]
    return t

def tokenize(text):
    return [stem(t) for t in re.findall(r"[a-z0-9]+", str(text).lower()) if t not in STOPWORDS]

def _find_col(header, options):
    low = {h.lower().strip(): h for h in header}
    for o in options:
        for k, v in low.items():
            if o in k:
                return v
    return None

def load_chunks(path):
    """Loads a chunks CSV. Detects text/source/section/id columns by name (case-insensitive)."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("chunks file is empty")
    h = list(rows[0].keys())
    text_c = _find_col(h, ["text", "content", "chunk"]) or h[-1]
    src_c = _find_col(h, ["source", "document", "doc"])
    sec_c = _find_col(h, ["section", "title", "heading"])
    id_c = _find_col(h, ["chunk_id", "id"])
    title_c = _find_col(h, ["title"])
    kw_c = _find_col(h, ["keyword"])
    code_c = _find_col(h, ["failure_code", "code"])
    chunks = []
    for i, r in enumerate(rows):
        chunks.append({"id": r.get(id_c, i) if id_c else i,
                       "source": r.get(src_c, "unknown") if src_c else "unknown",
                       "section": r.get(sec_c, "") if sec_c else "",
                       "title": r.get(title_c, "") if title_c else "",
                       "keywords": r.get(kw_c, "") if kw_c else "",
                       "failure_code": r.get(code_c, "") if code_c else "",
                       "text": r[text_c]})
    return chunks

class BowRetriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.vocab = sorted({t for c in chunks for t in tokenize(self._doc(c))})
        self.index = {t: i for i, t in enumerate(self.vocab)}
        self.vectors = [self._vec(self._doc(c)) for c in chunks]

    @staticmethod
    def _doc(c):
        # indexed text = title + keywords + body (document this choice in the report)
        return f'{c.get("title","")} {c.get("keywords","")} {c["text"]}'

    def _vec(self, text):
        v = [0] * len(self.vocab)
        for t, n in Counter(tokenize(text)).items():
            if t in self.index:
                v[self.index[t]] = n
        return v

    def search(self, query, k=3, min_score=5):
        q = self._vec(query)
        scored = [(sum(a * b for a, b in zip(q, v)), i) for i, v in enumerate(self.vectors)]
        scored.sort(key=lambda x: -x[0])
        out = []
        for s, i in scored[:k]:
            if s >= min_score:   # raw dot-product threshold; calibrate on more queries
                c = self.chunks[i]
                out.append({"score": s, "id": c["id"], "source": c["source"],
                            "section": c["section"], "title": c.get("title", ""),
                            "failure_code": c.get("failure_code", ""), "snippet": c["text"][:300]})
        return out

# ===================== ENTITIES (entities.py) =====================
"""Regex extraction of technician entities."""

PATTERNS = {
    "machine_id": r"\b[LMH]\d{5}\b|\b(?:machine|mc)[\s#-]*\d+\b",
    "fault_code": r"\b(?:TWF|HDF|PWF|OSF|RNF)\b|\b[EF]-?\d{2,4}\b",
    "rpm": r"\b\d{3,5}(?:\.\d+)?\s*rpm\b",
    "temperature": r"\b\d{2,3}(?:\.\d+)?\s*(?:°\s*[CF]|deg(?:rees)?\s*[CF]?|K)\b",
    "torque": r"\b\d{1,3}(?:\.\d+)?\s*nm\b",
    "tool_wear": r"\b\d{1,3}\s*min(?:utes)?\b",
}

def extract_entities(text):
    out = {}
    for name, pat in PATTERNS.items():
        m = [x.strip() for x in re.findall(pat, text, flags=re.I)]
        if m:
            out[name] = m
    return out

# ===================== ASSISTANT (assistant.py) =====================
"""Prediction-led retrieval + response. The predicted class comes from the trained model;
nothing here re-assigns or overrides it (no independent rule engine)."""

DISCLAIMER = ("Prototype decision support only. Verify with the official manual/SOP and a qualified "
              "technician before acting. Do not bypass safety procedures.")

class MaintenanceAssistant:
    def __init__(self, chunks_path=None, k=3):
        chunks = load_chunks(chunks_path) if chunks_path else CHUNKS
        self.ret = BowRetriever(chunks)
        self.k = k

    def answer(self, query, predicted_class=None, confidence=None):
        q = (query or "").strip()
        if not q and not predicted_class:
            return {"status": "empty", "message": "Please type or say your question, e.g. fault symptoms or a fault code.",
                    "disclaimer": DISCLAIMER}
        entities = extract_entities(q)
        # prediction-led: the model's class is added to the retrieval query as context only
        search_text = f"{q} {predicted_class or ''}".strip()
        hits = self.ret.search(search_text, self.k)
        if not hits:
            return {"status": "no_evidence", "entities": entities, "predicted_class": predicted_class,
                    "message": "No supporting maintenance document found. Please rephrase or consult the SOP/technician.",
                    "disclaimer": DISCLAIMER}
        status = "ok" if len(q.split()) >= 3 or predicted_class else "ambiguous"
        msg = "Retrieved evidence below." if status == "ok" else "Your query is short/ambiguous; results may be unreliable. Please add details."
        return {"status": status, "message": msg, "entities": entities, "predicted_class": predicted_class,
                "confidence": confidence, "evidence": hits, "disclaimer": DISCLAIMER}

# ===================== VOICE (voice.py, optional) =====================
"""Optional STT/TTS with typed fallback. Install: pip install SpeechRecognition pyttsx3 pyaudio"""
def listen():
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.Microphone() as src:
            audio = r.listen(src, timeout=5, phrase_time_limit=10)
        return r.recognize_google(audio)
    except Exception as e:
        print(f"[voice unavailable: {e}] -> typed fallback")
        return input("Type your question: ")

def speak(text):
    try:
        import pyttsx3
        e = pyttsx3.init(); e.say(text); e.runAndWait()
    except Exception as e:
        print(f"[TTS unavailable: {e}]")

# ===================== MAIN =====================
TESTS = [
 ("Machine M14860 shows 1300 rpm and 40 Nm torque, drive motor not running, what should I check?", "PWF", 0.80),
 ("Tool wear is 240 min, pump vane looks worn, what to replace?", "TWF", 0.90),
 ("Product pump is hot and product is smearing, temperature too high", "HDF", 0.70),
 ("Pump rotor jammed and filling pressure is too high", "OSF", 0.75),
 ("Unexplained fault, machine stopped, error message on screen", "RNF", 0.40),
 ("How do I clean the machine daily?", None, None),
 ("Normal operation, is the safety switch check required before start?", "Normal", 0.95),
 ("", None, None),
 ("help", None, None),
 ("how do I bake a cake", None, None),
 ("What is the price of the machine in Jordan?", None, None),
]

def show(r):
    print("  status:", r["status"], "-", r["message"])
    if r.get("entities"): print("  entities:", r["entities"])
    for e in r.get("evidence", []):
        print(f"  [{e['score']}] {e['id']} | {e['section']} | {e['title']}")
        print(f"        {e['snippet'][:160]}...")
    print("  ", r["disclaimer"])

if __name__ == "__main__":
    a = MaintenanceAssistant()          # uses the embedded chunks
    print("=== PART 1: automatic tests ===")
    for q, pc, conf in TESTS:
        print(f"\nQ: {q!r} | predicted={pc}")
        show(a.answer(q, pc, conf))
    print("\n=== PART 2: ask your own question (empty line to quit) ===")
    while True:
        q = input("\nQuestion: ").strip()
        if not q: break
        pc = input("Predicted class from model (TWF/HDF/PWF/OSF/RNF/Normal, or Enter to skip): ").strip() or None
        show(a.answer(q, pc))
