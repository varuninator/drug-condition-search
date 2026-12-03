# Dataset quality review

100 records; 100 distinct SET IDs; 100 distinct active ingredient names; no exact duplicate indication texts.

Every record passed: human prescription label, exactly one active ingredient matching the requested generic name, nonempty indication text (at least 80 characters), exact extracted-text agreement with saved XML, matching XML SET ID, and source link consistency.

Indication lengths: 107–8638 characters.

## Scope and review limits

This is a manually selected convenience corpus, not a representative sample of all drugs. It includes cardiovascular, diabetes, gastrointestinal, migraine, seizure, psychiatric, respiratory, and antibiotic labels. One formulation is retained per requested drug; do not generalize its indications to all formulations.

Automated checks establish data consistency, not clinical relevance. Label-title and opening-passage inspection is a surface review; the complete 100 labels have not received a clinical review. Indication sections include background mentions, limitations, and negative statements. Search matches still require independent relevance judgments.

Some labels repeat information between summary and detailed indication sections. Distinct source passages are retained, which can affect term frequency. Original XML and SHA-256 hashes are retained for audit.

Skipped collection attempts: 0; details are in collection_manifest.json.

## Source text artifacts

Replacement characters found in source-derived indication text: none. These are preserved rather than silently rewriting source text.

## Inventory

| Requested drug | Active ingredient | Characters | Source |
|---|---|---:|---|
| lisinopril | lisinopril | 3324 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e56f3738-3103-3ba4-e053-2a95a90aebb4) |
| amlodipine | amlodipine besylate | 3993 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3e0fbf93-cc64-4fa5-b586-c2020614c884) |
| metformin | metformin hydrochloride | 412 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=b8004451-7b26-425b-b5ea-cbb1b08e30e3) |
| atorvastatin | atorvastatin calcium trihydrate | 2174 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9786388d-ac8d-4646-9fe4-b33e8fda86b2) |
| omeprazole | omeprazole | 3193 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=205652e1-7fbc-4b6a-bbd6-2fd346d812df) |
| sumatriptan | sumatriptan succinate | 977 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f235152e-dd8d-4679-9d9f-404fe5ff4fba) |
| topiramate | topiramate | 1000 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=32b48ea0-a215-43b8-83b4-a5435a686d68) |
| fluoxetine | fluoxetine hydrochloride | 2385 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=60264e51-23c9-24a4-e063-6394a90aa302) |
| sertraline | sertraline hydrochloride | 624 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=cac718b8-64bc-4aca-9b22-f2b00077bd41) |
| montelukast | montelukast sodium | 1523 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=a4dc63cf-8145-42f4-9437-93b414d2aed4) |
| losartan | losartan potassium | 4034 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=df4f55f0-fb11-4f6f-a7ed-127b50f955fc) |
| valsartan | valsartan | 3906 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=7ea2fdf1-4fda-47a7-8110-62fb6468c989) |
| irbesartan | irbesartan | 3373 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=bc07bbf5-b1c6-4854-b6af-e06520c20728) |
| candesartan | candesartan cilexetil | 3543 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9da86c48-5911-4512-8c71-eca4a6418cf6) |
| olmesartan | olmesartan medoxomil | 3081 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=05a807bf-5175-43a2-a676-215bba2645a8) |
| enalapril | enalapril maleate | 818 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9391b8d8-2217-4838-8976-1a5ad90ef4ca) |
| ramipril | ramipril | 4359 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=45707435-4fc8-457e-9ff2-02d7be9b4a6e) |
| benazepril | benazepril hydrochloride | 2842 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=1a7b373a-9b74-4b9d-93fb-081614222e30) |
| metoprolol | metoprolol tartrate | 544 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=09566368-f91d-43a3-b683-30c844fb125a) |
| atenolol | atenolol | 3366 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f682a775-2255-05e2-e053-2a95a90ac3f3) |
| carvedilol | carvedilol | 1161 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=08aa41bb-38a1-4679-8236-04942538d4d6) |
| bisoprolol | bisoprolol fumarate | 156 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6517d564-ea55-4084-a8ab-34fea548c24e) |
| propranolol | propranolol hydrochloride | 1914 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=554c7446-8407-460e-b157-f860c5afbf12) |
| diltiazem | diltiazem hydrochloride | 220 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f276d9fe-a685-4d99-ad82-d4452ef4ba98) |
| verapamil | verapamil hydrochloride | 2252 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=03c5daf8-5399-4d89-a747-9a9d7667b6e4) |
| nifedipine | nifedipine | 4694 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=86c1bdae-c749-4ec3-90f6-7ebe8e76c461) |
| hydrochlorothiazide | hydrochlorothiazide | 1881 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f795db5e-d5ef-4a20-e053-6394a90a7fda) |
| chlorthalidone | chlorthalidone | 1911 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=08b7ee65-53a5-ffbb-e063-6294a90ad4ee) |
| furosemide | furosemide | 878 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c71371a7-75c5-45b8-b762-8d782d4c71bc) |
| spironolactone | spironolactone | 4734 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=8f0291a9-c8a6-4298-a540-23abc01fae09) |
| torsemide | torsemide | 3271 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=5eeca7b4-92ac-bb1f-e063-6394a90a036a) |
| rosuvastatin | rosuvastatin calcium | 1579 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3dd06868-6b71-4ddd-bc9c-57e1cf6656a5) |
| pravastatin | pravastatin sodium | 1724 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=03e27551-b3bf-47dd-b3ec-cd9a66ace3c4) |
| simvastatin | simvastatin | 1805 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f71f71db-e0dd-6609-e053-6294a90a4450) |
| lovastatin | lovastatin | 5627 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ac86821f-d741-4ab1-bd03-ce8797dd4f34) |
| ezetimibe | ezetimibe | 2364 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=5f5644a9-e019-4e5d-ab6f-3d30b1024c5a) |
| fenofibrate | fenofibrate | 1582 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3f4e5db8-5bfb-4b24-8465-9757cbaad2be) |
| gemfibrozil | gemfibrozil | 4398 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=fb6c1b70-9f1c-4195-8d64-88fab56c8c63) |
| glipizide | glipizide | 529 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0df8f606-97b3-463c-a132-338cf4630a71) |
| glimepiride | glimepiride | 603 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2794f86b-d521-414b-8154-5dd1e2519653) |
| glyburide | glyburide | 134 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=7e661288-2d24-4403-86a1-754afa1d04ff) |
| pioglitazone | pioglitazone hydrochloride | 949 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=04577c39-a9c0-4c66-a775-4c79e2c3dea5) |
| sitagliptin | sitagliptin phosphate | 891 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=5f6da02c-aec6-2129-e063-6294a90abb11) |
| linagliptin | linagliptin | 980 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=cbdbd4b2-c07b-00e1-e053-2995a90a5fc9) |
| empagliflozin | empagliflozin | 2764 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=942a82a4-cbbd-4e44-9965-8d03f767912b) |
| dapagliflozin | dapagliflozin | 1680 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c4264ff6-5199-49e9-91d3-3ad67b42f88d) |
| canagliflozin | canagliflozin | 1938 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4e946ba3-02c4-4a10-9d5e-f2d87b534dc3) |
| acarbose | acarbose | 139 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=d1b627e1-d78d-47dd-93f5-2bf4998466ba) |
| repaglinide | repaglinide | 532 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6ae28683-28cc-408e-90f9-6a3dddfc668d) |
| pantoprazole | pantoprazole sodium | 1323 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=fbd035d0-529c-6033-e053-6294a90abf07) |
| lansoprazole | lansoprazole | 4461 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=a9dd7e56-1aee-5f0b-e053-2995a90a43bf) |
| esomeprazole | esomeprazole magnesium | 3418 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=1e92676a-6c59-796d-e063-6294a90aaab4) |
| rabeprazole | rabeprazole sodium | 2641 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9ea2552c-873c-4ab2-84b0-dd54e84e4eee) |
| famotidine | famotidine | 1317 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6632e0c2-5b32-0e4f-e053-2991aa0a34d3) |
| sucralfate | sucralfate | 109 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=7d1907c9-d292-4cf9-bb63-ebad771bddab) |
| mesalamine | mesalamine | 155 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=7d650a0d-481a-4df0-a6c8-6e12736482be) |
| sulfasalazine | sulfasalazine | 249 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3254432e-87a4-4af0-afd1-d9e6f1b0efd4) |
| rizatriptan | rizatriptan benzoate | 1431 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4de33a24-db69-444a-b04d-c69ccba57ab2) |
| zolmitriptan | zolmitriptan | 964 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e6628b7a-0b63-4e6f-a5e7-2fa195265235) |
| naratriptan | naratriptan hydrochloride | 936 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=63ea356f-0895-4540-b242-8e611eacd938) |
| eletriptan | eletriptan hydrobromide | 1005 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=49686c51-bbd9-45f0-92b1-8ffa81612e35) |
| frovatriptan | frovatriptan succinate | 995 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=92c91060-c06e-4a8a-b586-a3fb25c33433) |
| almotriptan | almotriptan malate | 1921 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6fa380c4-c885-4743-85bf-88819ae68645) |
| levetiracetam | levetiracetam | 1021 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3d88adda-9580-44bf-b75c-d615c973c1e1) |
| lamotrigine | lamotrigine | 2327 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e08920c2-04a3-4fb5-acc5-0af3140f82e9) |
| carbamazepine | carbamazepine | 919 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=84f4484d-b1ef-45b3-9b37-b4d8df7d6ccd) |
| oxcarbazepine | oxcarbazepine | 672 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2515391e-3a88-4226-92e5-f641c8409fe5) |
| lacosamide | lacosamide | 531 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=614490ce-a62c-4222-8e4b-ce802cf63028) |
| gabapentin | gabapentin | 246 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ec1c621b-db2a-1567-e053-2995a90a8695) |
| pregabalin | pregabalin | 670 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=11034861-eef2-4996-8082-afc3c1769171) |
| zonisamide | zonisamide | 107 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=53ecba6c-0de4-4e11-81d5-6deac79accd5) |
| escitalopram | escitalopram oxalate | 488 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=de803217-6d32-4ef8-afe7-02462f37bf0c) |
| citalopram | citalopram hydrobromide | 279 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0a967468-3869-4c8c-849f-9fc3a8dcc489) |
| paroxetine | paroxetine hydrochloride hemihydrate | 655 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=326e8ab0-6886-4749-9544-885b37070051) |
| venlafaxine | venlafaxine hydrochloride | 641 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9e745ad7-be4f-4369-be23-587e1154e4ab) |
| duloxetine | duloxetine hydrochloride | 842 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ac903bda-76af-4aba-9c8a-ebf7066e05ee) |
| desvenlafaxine | desvenlafaxine succinate | 332 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=643bfe62-7885-4db4-9fff-5d8552b53d14) |
| bupropion | bupropion hydrochloride | 550 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=867d3876-6974-4e89-bc45-9e60e84b401c) |
| mirtazapine | mirtazapine | 231 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3b7a5f44-8da6-4196-bb5d-8d2770af1b3a) |
| trazodone | trazodone hydrochloride | 257 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=525bca86-54a1-4ae3-bce5-9082e41e513a) |
| amitriptyline | amitriptyline hydrochloride | 129 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=d46ff585-7082-4a7c-a88f-2acf3be0f1d5) |
| nortriptyline | nortriptyline hydrochloride | 177 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ba4edb34-82ac-4c98-8abd-fd6176838c78) |
| clomipramine | clomipramine hydrochloride | 1971 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=eff91018-5a5e-4426-96ae-71ecd82273b7) |
| fluvoxamine | fluvoxamine maleate | 1004 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9972efbb-46cd-45b7-b71c-35032311b70c) |
| buspirone | buspirone hydrochloride | 2659 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=a9fc7091-b3ce-45fd-8d89-aeebdd81c327) |
| albuterol | albuterol sulfate | 188 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=574824f3-51cc-4b94-9c10-e3204d8b19f8) |
| levalbuterol | levalbuterol hydrochloride | 442 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=58beb877-b94a-bbe0-e063-6294a90a7fe0) |
| budesonide | budesonide | 773 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3a18d5a7-04c5-4137-8155-70a8adc0a48b) |
| fluticasone | fluticasone propionate | 569 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=531fac72-94c4-44e1-a40e-3719823e670e) |
| tiotropium | tiotropium bromide monohydrate | 559 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=496b38ee-45b6-4bb2-a35e-9023c3b73719) |
| zafirlukast | zafirlukast | 125 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=baba507f-6557-4551-815c-9ab6606e4ee1) |
| amoxicillin | amoxicillin | 3639 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=156ef8e9-b6e4-4512-865f-7139c90c8f9b) |
| azithromycin | azithromycin dihydrate | 4439 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=a81212ef-76b6-4bd7-8706-3d2b05ee34f9) |
| doxycycline | doxycycline hyclate | 3829 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=53deb73a-c828-46e8-994e-d84e3bf8dc98) |
| cephalexin | cephalexin | 2028 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ee0603a5-0758-4968-89e3-1aa95e9967f2) |
| ciprofloxacin | ciprofloxacin hydrochloride | 8638 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2491e6a9-3415-43b9-b31b-67331f52806a) |
| levofloxacin | levofloxacin | 8616 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=794d69ae-5e24-49c5-a9ba-096e9128e8ca) |
| clindamycin | clindamycin phosphate | 1125 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=b52bdaf7-3b54-4165-9ab0-9dfa08170e47) |
| metronidazole | metronidazole | 130 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0b6f6fbd-0292-4c48-a4ae-c24b5f0c8f74) |
| nitrofurantoin | nitrofurantoin | 1810 | [Label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ce4afef1-22c1-4a1c-a102-a32fb6a2e045) |
