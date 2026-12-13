/**
 * Urban Company 90-day repeat booking: two Google Forms
 * ------------------------------------------------------
 * Form 1: Customer Retention Survey (Survey A returners / Survey B non-returners, branched)
 * Form 2: Post-Service Expectations Survey (Survey C, everyone)
 *
 * HOW TO USE
 * 1. https://script.google.com -> New project -> paste this file -> Save
 * 2. Choose "createRetentionForms" -> Run -> approve (Forms + Sheets, your account only)
 * 3. Execution log prints the public link and the response-sheet link of each form
 * 4. Share the two public links (WhatsApp groups, LinkedIn, friends and family)
 *
 * No phone numbers, addresses, invoices or screenshots are asked for. Email is optional,
 * only for people who opt in to a 15-minute follow-up call.
 */
function createRetentionForms() {
  var f1 = buildRetentionForm_();
  var f2 = buildExpectationsForm_();
  [['Form 1 (retention)', f1], ['Form 2 (expectations)', f2]].forEach(function (p) {
    var ss = SpreadsheetApp.create(p[0] + ' responses');
    p[1].setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
    Logger.log(p[0] + '\n  public: ' + p[1].getPublishedUrl() +
      '\n  edit:   ' + p[1].getEditUrl() + '\n  sheet:  ' + ss.getUrl());
  });
}

var CATS_ = ['AC servicing', 'Deep cleaning', 'Salon / beauty', 'Plumbing', 'Electrical'];
var BOOKINGS_ = ['Once', '2–3 times', '4–5 times', 'More than 5 times'];
var EXPERIENCE_ = ['Excellent', 'Good', 'Average', 'Poor', 'Very poor'];

function base_(title, desc) {
  var f = FormApp.create(title);
  f.setDescription(desc + '\n\nIndependent student research, not affiliated with Urban Company. ' +
    'Anonymous unless you leave an email for a follow-up chat. We never ask for phone numbers, ' +
    'addresses, invoices or screenshots.');
  f.setCollectEmail(false);
  f.setProgressBar(true);
  f.setConfirmationMessage('Thank you! Your answers really help.');
  return f;
}

function mc_(f, title, choices, other) {
  var q = f.addMultipleChoiceItem().setTitle(title).setChoiceValues(choices).setRequired(true);
  if (other) q.showOtherOption(true);
  return q;
}

function cb_(f, title, choices, other) {
  var q = f.addCheckboxItem().setTitle(title).setChoiceValues(choices).setRequired(true);
  if (other) q.showOtherOption(true);
  return q;
}

function optIn_(f) {
  f.addPageBreakItem().setTitle('Optional: 15-minute follow-up call');
  f.addTextItem().setTitle('Which city do you live in?');
  f.addTextItem()
    .setTitle('Happy to chat for 15 minutes about this? Leave an email (optional).')
    .setHelpText('Used only to schedule the call, then deleted.');
}

function buildRetentionForm_() {
  var f = base_('How you get home services done – 5-minute survey',
    'For anyone who has completed at least one Urban Company booking.');

  var consent = f.addMultipleChoiceItem()
    .setTitle('Do you agree to take part? Answers are used only for this research.')
    .setRequired(true);
  var screen = f.addMultipleChoiceItem()
    .setTitle('After your FIRST completed Urban Company booking, did you complete ANOTHER ' +
      'Urban Company booking (any service) within the next 90 days?')
    .setRequired(true);

  // ---- Survey A: returners ----
  var pA = f.addPageBreakItem().setTitle('You booked again');
  mc_(f, 'Which Urban Company service did you book most recently?', CATS_, true);
  mc_(f, 'How did you first discover Urban Company?',
    ['Google search', 'Play Store / App Store', 'Friends or family', 'Social media', 'Advertisement'], true);
  mc_(f, 'How many times have you booked Urban Company in total?', BOOKINGS_);
  mc_(f, 'How would you describe your experience with your first booking?', EXPERIENCE_);
  mc_(f, 'After your first service was completed, did you actively think about booking another service?',
    ['Yes, immediately', 'Yes, after a few weeks', 'Only when another need arose', 'No']);
  cb_(f, 'What influenced your decision to book Urban Company again?',
    ['Previous positive experience', 'Convenience of booking', 'Trust in service professionals',
     'Availability of different services', 'Easy scheduling', 'Recommendations'], true);
  mc_(f, 'When you needed another home service, what was your first choice?',
    ['Urban Company', 'Local service provider', 'Friends / family recommendation', 'Neighbourhood provider'], true);
  mc_(f, 'Did you consider any alternative before booking again?', ['Yes', 'No']);
  f.addParagraphTextItem().setTitle('What makes Urban Company easier or more difficult to use compared with local providers?');
  f.addParagraphTextItem().setTitle('What additional feature would make you more likely to use Urban Company regularly?');
  var endA = f.addPageBreakItem().setTitle('Almost done');

  // ---- Survey B: non-returners ----
  var pB = f.addPageBreakItem().setTitle('You did not book again (this is the most useful group for us)');
  mc_(f, 'Which service did you book from Urban Company?', CATS_, true);
  mc_(f, 'How many times have you booked Urban Company in total?', BOOKINGS_);
  mc_(f, 'How was your experience with your last completed booking?', EXPERIENCE_);
  mc_(f, 'After the service was completed, did you have any further home-service requirements?',
    ['Yes, within 30 days', 'Yes, within 31–60 days', 'Yes, within 61–90 days', "No, I didn't need another service"]);
  cb_(f, 'If you needed another service, how did you get it done?',
    ['Local service provider', 'Urban Company', 'Through a neighbour', 'Through friends or family',
     'Did it myself', 'Postponed the service', 'Not applicable'], true);
  mc_(f, 'What was the primary reason you did not book Urban Company again?',
    ["Didn't need another service", 'Forgot about the platform', 'Found a local provider',
     'Booking process was inconvenient', "Didn't know which service I needed",
     'Preferred a familiar professional', "Didn't find the right service"], true);
  cb_(f, 'When you need a home service, how do you usually realise that it is required?',
    ['Something breaks or stops working', 'Periodic maintenance reminder', 'Seasonal requirements',
     'Family members identify the need', 'I follow a regular household maintenance routine']);
  cb_(f, 'Where do you usually look for a service provider?',
    ['Google', 'Urban Company', 'WhatsApp groups', 'Neighbours', 'Friends / family', 'Local shops or vendors']);
  mc_(f, 'Would you consider using Urban Company for a different service category?',
    ['Definitely', 'Probably', 'Not sure', 'Probably not', 'Definitely not']);
  f.addParagraphTextItem().setTitle('What would make you consider Urban Company the next time you need a home service?');

  // ---- end ----
  var pEnd = f.addPageBreakItem().setTitle('Optional: 15-minute follow-up call');
  f.addTextItem().setTitle('Which city do you live in?');
  f.addTextItem()
    .setTitle('Happy to chat for 15 minutes about this? Leave an email (optional).')
    .setHelpText('Used only to schedule the call, then deleted.');

  consent.setChoices([consent.createChoice('Yes', FormApp.PageNavigationType.CONTINUE),
    consent.createChoice('No', FormApp.PageNavigationType.SUBMIT)]);
  screen.setChoices([screen.createChoice('Yes', pA), screen.createChoice('No', pB),
    screen.createChoice('Not sure', pB)]);
  // A page break's go-to applies to the page before it: after Survey A, jump past Survey B
  endA.setGoToPage(pEnd);
  return f;
}

function buildExpectationsForm_() {
  var f = base_('After the service: what would help you – 4-minute survey',
    'For anyone who has recently completed an Urban Company booking, whether or not they booked again.');
  var consent = f.addMultipleChoiceItem()
    .setTitle('Do you agree to take part? Answers are used only for this research.')
    .setRequired(true);
  f.addPageBreakItem().setTitle('After your booking');
  cb_(f, 'After your service was completed, what did you expect Urban Company to do next?',
    ['Nothing further', 'Provide service-related recommendations', 'Remind me about future maintenance',
     'Share service history', 'Provide tips for maintaining my home', 'Help me discover other relevant services']);
  mc_(f, 'Did you receive any useful follow-up communication after your booking?', ['Yes', 'No', "Don't remember"]);
  mc_(f, 'Do you maintain a schedule for household maintenance?',
    ['Yes, digitally', 'Yes, manually', 'No, I manage it whenever required']);
  cb_(f, 'How do you currently remember recurring household maintenance requirements?',
    ['Calendar reminders', 'WhatsApp messages', 'Family members remind me', 'Service professionals remind me',
     'I remember myself', "I don't track them"]);
  f.addParagraphTextItem().setTitle('Which household services do you typically need throughout the year?');
  mc_(f, 'Would a consolidated household maintenance history be useful?',
    ['Very useful', 'Somewhat useful', 'Neutral', 'Not useful']);
  mc_(f, 'Would you find it useful if an app helped you identify when a service might be needed again?',
    ['Yes', 'No', 'Maybe']);
  f.addParagraphTextItem().setTitle('What information would you want to see before deciding to book a home service?');
  mc_(f, 'Would you prefer planned maintenance or booking only when something goes wrong?',
    ['Planned maintenance', 'Reactive booking', 'A combination of both']);
  f.addParagraphTextItem().setTitle('Describe one thing that would make managing household services easier for you.');
  optIn_(f);
  consent.setChoices([consent.createChoice('Yes', FormApp.PageNavigationType.CONTINUE),
    consent.createChoice('No', FormApp.PageNavigationType.SUBMIT)]);
  return f;
}
