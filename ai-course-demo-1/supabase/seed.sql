-- More fictional FAQs for the Sahaay classroom demo.
-- Safe to run more than once: a question that already exists is skipped.

insert into public.faq_entries (question, answer, is_published)
select new_faq.question, new_faq.answer, true
from (
  values
    ('How do I cancel my order?', 'In this demo shop, you can cancel free of charge until the order is shipped. Open My Orders and choose Cancel.'),
    ('Can I exchange an item for another size?', 'Yes. In this demo shop, size exchanges are free within 14 days of delivery, as long as the new size is in stock.'),
    ('What should I do if my item arrives damaged?', 'Sorry about that! In this demo, send a photo within 48 hours of delivery and we will arrange a pretend replacement.'),
    ('I received the wrong product. What now?', 'In this demo shop, we collect the wrong product for free and send the correct one within 3 days.'),
    ('Which payment methods do you accept?', 'This demo shop pretends to accept UPI, credit cards, debit cards, net banking and cash on delivery.'),
    ('Is cash on delivery available?', 'Yes. In this demo shop, cash on delivery is available for orders up to Rs. 5,000.'),
    ('Why did my payment fail?', 'Payments usually fail because of a wrong OTP or a bank timeout. In this demo, any amount deducted is returned within 3 days.'),
    ('How do I use a coupon code?', 'Enter the code at checkout and press Apply. Try the pretend coupon SAHAAY10 for 10% off in this demo shop.'),
    ('How much does shipping cost?', 'In this demo shop, shipping is free above Rs. 499. Below that, it costs Rs. 49.'),
    ('Do you offer express shipping?', 'Yes. In this demo shop, express shipping arrives the next day in 12 pretend cities and costs Rs. 99.'),
    ('Do you ship internationally?', 'Not yet. This demo shop only ships to pretend addresses within India.'),
    ('How do I reset my password?', 'Choose Forgot password on the sign-in page. In this demo, a pretend reset link stays valid for 30 minutes.'),
    ('How do I update my phone number?', 'Open Profile, choose Phone number and confirm the pretend OTP sent to your new number.'),
    ('How do I delete my account?', 'Open Settings, then Privacy, then Delete account. In this demo, the account closes after 7 days.'),
    ('Where can I download my invoice?', 'Open My Orders, select the order and choose Download invoice. It appears once the order has shipped.'),
    ('Do your products have a warranty?', 'In this demo shop, electronics have a 1-year warranty and home appliances have 2 years.'),
    ('When will an out of stock item be back?', 'Most items are restocked within 10 days in this demo shop. Press Notify me on the product page for an alert.'),
    ('Do you offer gift wrapping?', 'Yes. In this demo shop, festive gift wrapping costs Rs. 30 and includes a handwritten card.'),
    ('How do loyalty points work?', 'In this demo shop, you earn 1 point for every Rs. 100 spent. 50 points give you Rs. 50 off.'),
    ('How can I talk to a support agent?', 'Our pretend support agents are available from 9 am to 9 pm, Monday to Saturday.')
) as new_faq (question, answer)
where not exists (
  select 1 from public.faq_entries as existing
  where existing.question = new_faq.question
);
