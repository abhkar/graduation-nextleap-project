/**
 * Urban Company repeat-booking survey + interview screener
 * ---------------------------------------------------------
 * HOW TO USE
 * 1. Go to https://script.google.com → New project
 * 2. Delete the sample code, paste this whole file, click Save
 * 3. Select the function "createSurveyForm" and click Run
 * 4. Approve the permissions (Forms + Sheets, your own account only)
 * 5. Open View → Logs (or Execution log): it prints the form's edit link,
 *    its public link, and the response sheet link
 *
 * Note: by design, this form does NOT ask for phone numbers, addresses,
 * invoices or booking screenshots (fellowship rule). Email is optional
 * and only for people who opt in to a follow-up interview.
 */
function createSurveyForm() {
  var form = FormApp.create('Home services in your household – 5-minute survey');
  form.setDescription(
    'We are studying how households in India get home services done (cleaning, AC, ' +
    'plumbing, salon at home, etc.) and why people do or do not use an app again.\n\n' +
    'This is an independent student research project, not affiliated with Urban Company. ' +
    'It takes about 5 minutes. Responses are anonymous unless you choose to leave an ' +
    'email for a follow-up chat. We will never ask for your phone number, address, ' +
    'invoices or screenshots.'
  );
  form.setCollectEmail(false);
  form.setAllowResponseEdits(false);
  form.setProgressBar(true);
  form.setConfirmationMessage('Thank you! Your answers really help.');

  var AGREE = ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree'];
  var CATEGORIES = [
    'Home cleaning (deep clean, bathroom, kitchen, sofa)',
    'AC service / repair',
    'Other appliance repair (washing machine, fridge, RO, etc.)',
    'Plumber / electrician / carpenter',
    'Salon / spa at home (women)',
    'Salon / grooming at home (men)',
    'Pest control',
    'Painting / waterproofing',
    'Quick housekeeping (InstaHelp)'
  ];

  // ---------- PAGE 1: consent ----------
  var consent = form.addMultipleChoiceItem()
    .setTitle('Do you agree to take part? Your answers will be used only for this research.')
    .setRequired(true);

  // ---------- PAGE 2: screener ----------
  var pScreen = form.addPageBreakItem().setTitle('About you');
  var usedUC = form.addMultipleChoiceItem()
    .setTitle('Have you booked AND completed a service on Urban Company in the last 6 months?')
    .setRequired(true);

  // ---------- PAGE 3: profile ----------
  var pProfile = form.addPageBreakItem().setTitle('Your household');
  form.addListItem().setTitle('Which city do you live in?')
    .setChoiceValues(['Delhi NCR', 'Mumbai / Thane / Navi Mumbai', 'Bengaluru', 'Hyderabad',
      'Chennai', 'Pune', 'Kolkata', 'Ahmedabad', 'Jaipur', 'Chandigarh', 'Other'])
    .setRequired(true);
  form.addMultipleChoiceItem().setTitle('Who do you live with?')
    .setChoiceValues(['Alone', 'With flatmates', 'Partner / spouse, no children',
      'Family with young children', 'Family with elderly parents', 'Joint / large family'])
    .showOtherOption(true).setRequired(true);
  form.addMultipleChoiceItem().setTitle('Your home is…')
    .setChoiceValues(['Owned by me / my family', 'Rented', 'Company / PG accommodation'])
    .setRequired(true);
  form.addMultipleChoiceItem().setTitle('Your age')
    .setChoiceValues(['18–24', '25–34', '35–44', '45–54', '55+'])
    .setRequired(true);
  form.addMultipleChoiceItem().setTitle('How did you FIRST come to use Urban Company?')
    .setChoiceValues(['A friend / family member recommended it',
      'Neighbour or society / WhatsApp group', 'Instagram / YouTube / social media ad',
      'Searched on Google for a service', 'Found it on the app store',
      'Offline ad (hoarding, TV, print)', "Don't remember"])
    .showOtherOption(true).setRequired(true);
  form.addMultipleChoiceItem().setTitle('Roughly how many Urban Company bookings have you completed in total (ever)?')
    .setChoiceValues(['1', '2–3', '4–6', '7–10', 'More than 10'])
    .setRequired(true);

  // ---------- PAGE 4: the booking ----------
  form.addPageBreakItem().setTitle('Your Urban Company booking')
    .setHelpText('Think of a booking you completed on Urban Company in the last 6 months. ' +
      'If you had more than one, pick the EARLIEST one in that period.');
  form.addMultipleChoiceItem().setTitle('What service was it?')
    .setChoiceValues(CATEGORIES).showOtherOption(true).setRequired(true);
  form.addMultipleChoiceItem().setTitle('What made you book it at that time?')
    .setChoiceValues(['Something broke / stopped working',
      'Routine / planned maintenance', 'Festival, guests or an event coming up',
      'Moving into / out of a home', 'Season change (e.g. summer AC service)',
      'Self-care / treat', 'Someone recommended it'])
    .showOtherOption(true).setRequired(true);
  form.addScaleItem().setTitle('How satisfied were you with that service?')
    .setBounds(1, 5).setLabels('Very unhappy', 'Very happy').setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('Within about 3 months AFTER that booking, did you complete another booking on Urban Company?')
    .setHelpText('Do not count redos, warranty visits or bookings that were refunded.')
    .setChoiceValues(['Yes – the same type of service', 'Yes – a different type of service',
      'Yes – both same and different', 'No', 'Not sure'])
    .setRequired(true);
  form.addParagraphTextItem()
    .setTitle('After the professional left, what (if anything) did you expect to happen next?')
    .setHelpText('e.g. a reminder, care tips, a follow-up, nothing at all…');

  // ---------- PAGE 5: since then ----------
  form.addPageBreakItem().setTitle('Since that booking');
  form.addCheckboxItem()
    .setTitle('In the 3 months after that booking, which of these did your home need? (tick all)')
    .setChoiceValues(CATEGORIES.concat(['None of these']))
    .showOtherOption(true).setRequired(true);
  form.addCheckboxItem()
    .setTitle('For those needs, how did you get them done? (tick all that apply)')
    .setChoiceValues(['Booked on Urban Company',
      'Called a local person I already know (handyman, parlour, cleaner)',
      'Building / society maintenance staff',
      'Recommendation from neighbours or a WhatsApp group',
      'My regular house help / driver / family member did it',
      'Did it myself', 'Used another app or website',
      'Postponed it / still not done', 'Not applicable – no needs'])
    .showOtherOption(true).setRequired(true);
  form.addGridItem()
    .setTitle('How much do you agree with each statement?')
    .setRows([
      "When the need came up, Urban Company didn't come to mind",
      "I didn't know Urban Company offers the service I needed",
      'My regular local person handles these things',
      'The job felt too small or too urgent to book on an app',
      'I wanted the same professional again but could not easily get them',
      "I'm not sure when services like AC servicing or deep cleaning are actually due",
      'The price felt too high for that job',
      'I had a problem with my earlier booking'
    ])
    .setColumns(AGREE).setRequired(true);
  form.addMultipleChoiceItem().setTitle('Which best describes how you handle home services?')
    .setChoiceValues(['Planned – I schedule things in advance',
      'Reactive – I act when something breaks or looks bad',
      'Avoid – I put it off as long as possible',
      'Someone else in my home decides'])
    .setRequired(true);
  form.addParagraphTextItem()
    .setTitle('In your own words: what is the main reason you did, or did not, book again on Urban Company?')
    .setRequired(true);
  form.addParagraphTextItem()
    .setTitle('What would have made it easier to use Urban Company again? (no discounts or offers – think about anything else)');

  // ---------- PAGE 6: interview opt-in ----------
  var pOptIn = form.addPageBreakItem().setTitle('Optional: a 30-minute conversation');
  form.addMultipleChoiceItem()
    .setTitle('Would you be open to a 30-minute online chat about your experience?')
    .setChoiceValues(['Yes', 'No']).setRequired(true);
  form.addTextItem()
    .setTitle('If yes, your email (optional) – used only to schedule the chat, then deleted')
    .setValidation(FormApp.createTextValidation().requireTextIsEmail().build());

  // ---------- branching ----------
  consent.setChoices([
    consent.createChoice('Yes, I agree', pScreen),
    consent.createChoice('No', FormApp.PageNavigationType.SUBMIT)
  ]);
  usedUC.setChoices([
    usedUC.createChoice('Yes', pProfile),
    usedUC.createChoice('No / not sure', FormApp.PageNavigationType.SUBMIT)
  ]);

  // ---------- response sheet ----------
  var ss = SpreadsheetApp.create('UC repeat-booking survey – responses');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  Logger.log('Edit form:    ' + form.getEditUrl());
  Logger.log('Share link:   ' + form.getPublishedUrl());
  Logger.log('Responses:    ' + ss.getUrl());
}
