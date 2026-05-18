import pandas as pd
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker('pl_PL')

class DataGenerator:
    def clean_pl_chars(self, text):
        replacements = {
            'ą': 'a', 'ć': 'c', 'ę': 'e', 'ł': 'l', 'ń': 'n', 
            'ó': 'o', 'ś': 's', 'ź': 'z', 'ż': 'z',
            'Ą': 'a', 'Ć': 'c', 'Ę': 'e', 'Ł': 'l', 'Ń': 'n', 
            'Ó': 'o', 'Ś': 's', 'Ź': 'z', 'Ż': 'z'
        }
        for pl, latin in replacements.items():
            text = text.replace(pl, latin)
        return text.lower()

    def generate_identity(self):
        fname = fake.first_name()
        lname = fake.last_name()
        email_fname = self.clean_pl_chars(fname)
        email_lname = self.clean_pl_chars(lname)
        domain = fake.free_email_domain()
        email = f"{email_fname}.{email_lname}@{domain}"
        return fname, lname, email

    def get_base_profile(self, id_number):
        fname, lname, email = self.generate_identity()
        dob = fake.date_of_birth(minimum_age=18, maximum_age=85)
        
        return {
            'id': id_number,
            'first_name': fname,
            'last_name': lname,
            'email': email,
            'pesel': fake.pesel(date_of_birth=dob),
            'date_of_birth': dob,
            'address': fake.address().replace('\n', ', '),
            'phone_number': fake.phone_number(),
            'created_at': fake.date_time_between(start_date='-2y', end_date='-1y')
        }
# --- GENERATOR UŻYTKOWNIKÓW ---
class UserGenerator(DataGenerator):
    def generate(self, count):
        users = []
        for i in range(1, count + 1):
            base_data = self.get_base_profile(i)
            users.append(base_data)
        return pd.DataFrame(users)
# --- GENERATOR PERSONELU ---
class StaffGenerator(DataGenerator):
    def generate(self, count):
        staff_members = []
        job_titles = ['Weterynarz', 'Groomer', 'Recepcjonista', 'Technik']
        
        for i in range(1, count + 1):
            person_data = self.get_base_profile(i)
            clean_email = person_data['email'].split('@')[0] + "@petcare.pl"
            person_data['email'] = clean_email
            person_data['role'] = random.choice(job_titles)
            person_data['salary'] = fake.random_int(min=4000, max=12000)
            person_data['hire_date'] = fake.date_between(start_date='-5y', end_date='today')
            staff_members.append(person_data)
            
        return pd.DataFrame(staff_members)
    
# --- GENERATOR ZAMÓWIEŃ ---
class OrderGenerator(DataGenerator):
    def generate(self, users_df, services_df, count):
        orders = []
        order_items = []
        user_ids = users_df['id'].tolist()
        for i in range(1, count + 1):
            random_user_id = random.choice(user_ids)
            user_row = users_df.loc[users_df['id'] == random_user_id].iloc[0]
            user_created_at = pd.to_datetime(user_row['created_at'])
            delta_days = random.randint(0, 365)
            order_date = user_created_at + timedelta(days=delta_days, hours=random.randint(1, 23))
            if order_date > pd.Timestamp.now():
                order_date = pd.Timestamp.now() - timedelta(days=random.randint(1, 30))
            num_items = random.choices([1, 2, 3], weights=[70, 20, 10])[0]
            selected_services = services_df.sample(n=num_items)
            calculated_total_price = selected_services['price'].sum()
            status = random.choice(['Nowe', 'W realizacji', 'Zrealizowane', 'Anulowane'])
            if random.random() < 0.05:
                calculated_total_price = round(calculated_total_price * random.uniform(0.5, 1.5), 2) #błąd w cenie
            
            orders.append({
                'order_id': i,
                'user_id': random_user_id,
                'order_date': order_date,
                'total_price': round(calculated_total_price, 2),
                'status': status
            })
            for _, service in selected_services.iterrows():
                order_items.append({
                    'id': len(order_items) + 1, 
                    'order_id': i,             
                    'service_id': service['id'], 
                    'price_at_transaction': service['price']
                })
        return pd.DataFrame(orders), pd.DataFrame(order_items)
    
# --- GENERATOR PŁATNOŚCI ---
class PaymentGenerator(DataGenerator):
    def generate(self, orders_df):
        payments = []
        for index, row in orders_df.iterrows():
            if random.random() < 0.9: 
                order_date = row['order_date']
                time_delay = timedelta(minutes=random.randint(1, 2880)) 
                payment_date = order_date + time_delay
                
                if row['status'] == 'Anulowane':
                    pay_status = 'Zwrócona'
                else:
                    pay_status = random.choice(['Zrealizowana', 'Anulowana', 'Oczekująca'])

                payments.append({
                    'id': len(payments) + 1,
                    'order_id': row['order_id'],
                    'amount': row['total_price'],
                    'payment_date': payment_date,
                    'payment_method': random.choice(['Karta kredytowa', 'Gotówka', 'BLIK', 'Przelew']),
                    'status': pay_status,
                    'transaction_id': fake.uuid4()
                })

        # --- LOGIKA ANOMALII 
        num_anomalies = int(len(payments) * 0.02) # Celowe 2% błędnych danych 
        if num_anomalies > 0:
            duplicates = random.sample(payments, num_anomalies)
            payments.extend(duplicates) # Tworzenie duplikatów transakcji 

        return pd.DataFrame(payments)
    
# --- GENERATOR USŁUG ---
class ServiceGenerator(DataGenerator):
    def generate(self):
        # Cena i czas trwania są generowane losowo w określonym zakresie
        services_data = [
            # --- WETERYNARZ (ID 1-17) ---
            {
                'id': 1, 'name': 'Konsultacja ogólna', 'category': 'Weterynarz', 
                'price': round(random.uniform(100, 150), 0), 'duration': 30
            },
            {
                'id': 2, 'name': 'Konsultacja specjalistyczna', 'category': 'Weterynarz', 
                'price': round(random.uniform(200, 250), 0), 'duration': 60
            },
            {
                'id': 3, 'name': 'Badanie krwi', 'category': 'Weterynarz', 
                'price': round(random.uniform(100, 150), 0), 'duration': 60
            },
            {
                'id': 4, 'name': 'Badanie moczu', 'category': 'Weterynarz', 
                'price': round(random.uniform(70, 100), 0), 'duration': 60
            },
            {
                'id': 5, 'name': 'Badanie kału', 'category': 'Weterynarz', 
                'price': round(random.uniform(50, 100), 0), 'duration': 60
            },
            {
                'id': 6, 'name': 'Szczepienie kot', 'category': 'Weterynarz', 
                'price': round(random.uniform(80, 100), 0), 'duration': 60
            },
            {
                'id': 7, 'name': 'Szczepienie pies', 'category': 'Weterynarz', 
                'price': round(random.uniform(100, 150), 0), 'duration': 60
            },
            {
                'id': 8, 'name': 'Odrobaczanie', 'category': 'Weterynarz', 
                'price': round(random.uniform(100, 150), 0), 'duration': 60
            },
            {
                'id': 9, 'name': 'Czipowanie', 'category': 'Weterynarz', 
                'price': round(random.uniform(150, 200), 0), 'duration': 60
            },
            {
                'id': 10, 'name': 'Kastracja kocura', 'category': 'Weterynarz', 
                'price': round(random.uniform(250, 300), 0), 'duration': 120
            },
            {
                'id': 11, 'name': 'Kastracja kotki', 'category': 'Weterynarz', 
                'price': round(random.uniform(500, 800), 0), 'duration': 240
            },
            {
                'id': 12, 'name': 'Kastracja psa do 10kg', 'category': 'Weterynarz', 
                'price': round(random.uniform(500, 800), 0), 'duration': 120
            },
            {
                'id': 13, 'name': 'Kastracja psa powyżej 10kg', 'category': 'Weterynarz', 
                'price': round(random.uniform(800, 1200), 0), 'duration': 180
            },
            {
                'id': 14, 'name': 'Kastracja suki do 10kg', 'category': 'Weterynarz', 
                'price': round(random.uniform(800, 1200), 0), 'duration': 280
            },
            {
                'id': 15, 'name': 'Czyszczenie zębów (skaling)', 'category': 'Weterynarz',       
                'price': round(random.uniform(500, 800), 0), 'duration': 90
            },
            {
                'id': 16, 'name': 'Podanie kroplówki', 'category': 'Weterynarz',       
                'price': round(random.uniform(90, 150), 0), 'duration': 60
            },
            {
                'id': 17, 'name': 'Pobyt w szpitalu (doba)', 'category': 'Weterynarz',       
                'price': round(random.uniform(300, 500), 0), 'duration': 1440
            },

            # --- GROOMER PODSTAWOWY (ID 18-22) ---
            {
                'id': 18, 'name': 'Strzyżenie - Małe rasy', 'category': 'Groomer', 
                'price': round(random.uniform(100, 150), 0), 'duration': 90
            },
            {
                'id': 19, 'name': 'Strzyżenie - Średnie rasy', 'category': 'Groomer', 
                'price': round(random.uniform(150, 200), 0), 'duration': 120
            },
            {
                'id': 20, 'name': 'Strzyżenie - Duże rasy', 'category': 'Groomer', 
                'price': round(random.uniform(200, 250), 0), 'duration': 150
            },
            {
                'id': 21, 'name': 'Czyszczenie uszu/oczu', 'category': 'Groomer', 
                'price': round(random.uniform(10, 20), 0), 'duration': 15
            },
            {
                'id': 22, 'name': 'Obcinanie pazurów', 'category': 'Groomer', 
                'price': round(random.uniform(10, 20), 0), 'duration': 15
            },

            # --- DIETETYK ZWIERZĘCY (ID 23-25) ---
            {
                'id': 23, 'name': 'Pierwsza Konsultacja dietetyczna', 'category': 'Dietetyk zwierząt',
                'price': round(random.uniform(250, 450), 0), 'duration': 60
            },
            {
                'id': 24, 'name': 'Wizyta kontrolna', 'category': 'Dietetyk zwierząt',
                'price': round(random.uniform(150, 250), 0), 'duration': 30
            },
            {
                'id': 25, 'name': 'Konsultacja online', 'category': 'Dietetyk zwierząt',
                'price': round(random.uniform(100, 200), 0), 'duration': 90
            },

            # --- GROOMER SPA (KĄPIELE) (ID 26-34) ---
            {
                'id': 26, 'name': 'Strzyżenie małe psy (Pakiet SPA)', 'category': 'Groomer',
                'price': round(random.uniform(100, 150), 0), 'duration': 90
            },
            {
                'id': 27, 'name': 'Strzyżenie średnie psy (Pakiet SPA)', 'category': 'Groomer',
                'price': round(random.uniform(150, 200), 0), 'duration': 120
            },
            {
                'id': 28, 'name': 'Strzyżenie duże psy (Pakiet SPA)', 'category': 'Groomer',
                'price': round(random.uniform(200, 250), 0), 'duration': 120
            },
            {
                'id': 29, 'name': 'Kąpiel małe psy', 'category': 'Groomer',
                'price': round(random.uniform(80, 120), 0), 'duration': 60
            },
            {
                'id': 30, 'name': 'Kąpiel średnie psy', 'category': 'Groomer',
                'price': round(random.uniform(120, 160), 0), 'duration': 60
            },
            {
                'id': 31, 'name': 'Kąpiel duże psy', 'category': 'Groomer',
                'price': round(random.uniform(160, 200), 0), 'duration': 60
            },
            {
                'id': 32, 'name': 'Czyszczenie uszu/oczu', 'category': 'Groomer',
                'price': round(random.uniform(10, 20), 0), 'duration': 30
            },
            {
                'id': 33, 'name': 'Obcinanie pazurów', 'category': 'Groomer',
                'price': round(random.uniform(10, 20), 0), 'duration': 30
            },
            {
                'id': 34, 'name': 'Przygotowanie do wystawy', 'category':'Groomer',
                'price': round(random.uniform(500, 1500), 0), 'duration': 120
            },

            # --- BEHAWIORYSTA ZWIERZĘCY --- (ID 35-38) ---
            {
                'id': 35, 'name': 'Pierwsza konsultacja behawioralna', 'category': 'Behawiorysta zwierząt',
                'price': round(random.uniform(150, 450), 0), 'duration': 90
            },
            {
                'id': 36, 'name': 'Wizyta kolejna', 'category': 'Behawiorysta zwierząt',
                'price': round(random.uniform(100, 300), 0), 'duration': 60
            },
            {
                'id': 37, 'name': 'Konsultacja online', 'category': 'Behawiorysta zwierząt',
                'price': round(random.uniform(100, 250), 0), 'duration': 60
            },
            {
                'id': 38, 'name': 'Wizyta domowa', 'category':'Behawiorysta zwierząt',
                'price': round(random.uniform(200, 500), 0), 'duration': 60
            },
            {'id': 39, 'name': 'Specjalistyczna lęk separacyjny, agresja, szkolenie', 'category':'Behawiorysta zwierząt',
                'price': round(random.uniform(800, 1500), 0), 'duration': 180},
            # --- FIZJOTERAPEUTA (ID 40-40) ---
            {
                'id': 40, 'name': 'Konsultacja', 'category': 'Fizjoterapeuta',
                'price': round(random.uniform(100, 300), 0), 'duration': 60
            },
            {
                'id': 41, 'name': 'Masaż', 'category': 'Fizjoterapeuta',
                'price': round(random.uniform(80, 150), 0), 'duration': 60
            },
            {
                'id': 42, 'name': 'Laseroterapia', 'category': 'Fizjoterapeuta',
                'price': round(random.uniform(100, 250), 0), 'duration': 30
            },
            {
                'id': 43, 'name': 'Krioterapia', 'category': 'Fizjoterapeuta',
                'price': round(random.uniform(80, 200), 0), 'duration': 30
            },
            {
                'id': 44, 'name': 'Rehabilitacja wodna', 'category': 'Fizjoterapeuta',
                'price': round(random.uniform(150, 350), 0), 'duration': 45
            }
        ]
            
        return pd.DataFrame(services_data)

# --- GENERATOR TERMINÓW/GRAFIKÓw ---
class AppointmentGenerator(DataGenerator):
    def generate(self, services_df, staff_df, count):
        appointments = []
        # Pobieramy ID usług i personelu do losowania
        service_ids = services_df['id'].tolist()
        staff_ids = staff_df['id'].tolist()
        
        start_date = datetime.now() - timedelta(days=365) 
        
        for i in range(1, count + 1):
            random_days = random.randint(0, 400) 
            appt_date = start_date + timedelta(days=random_days)
            
            # Godziny pracy: 08:00 - 20:00
            hour = random.randint(8, 19)
            minute = random.choice([0, 15, 30, 45])
            appt_time = f"{hour:02d}:{minute:02d}:00"

            is_available = random.choice([True, False])
            
            appointments.append({
                'id': i,
                'service_id': random.choice(service_ids), 
                'staff_id': random.choice(staff_ids),    
                'date': appt_date.date(),                 
                'time': appt_time,                       
                'available': is_available,                
                'created_at': appt_date - timedelta(days=random.randint(1, 10)),
                'updated_at': appt_date
            })
            
        return pd.DataFrame(appointments)
            

# --- URUCHOMIENIE (Orkiestrator) ---
if __name__ == "__main__":
    print("1. Generowanie Użytkowników...")
    user_gen = UserGenerator()
    users_df = user_gen.generate(500)

    print("2. Generowanie Usług...")
    service_gen = ServiceGenerator()
    services_df = service_gen.generate()
    
    print("3. Generowanie Personelu...")
    staff_gen = StaffGenerator()
    staff_df = staff_gen.generate(20)
    
    print("4. Generowanie Zamówień...")
    order_gen = OrderGenerator()
    orders_df, order_items_df = order_gen.generate(users_df, services_df, count=1200)
    
    print("5. Generowanie Płatności...")
    payment_gen = PaymentGenerator()
    payments_df = payment_gen.generate(orders_df)

    
    print("6. Generowanie Terminów...")
    appointment_gen = AppointmentGenerator()    
    appointments_df = appointment_gen.generate(services_df, staff_df, count=2000)

    print("7. Eksport do CSV...")
    users_df.to_csv('users.csv', index=False)
    staff_df.to_csv('staff.csv', index=False)
    orders_df.to_csv('orders.csv', index=False)
    order_items_df.to_csv('order_items.csv', index=False)
    payments_df.to_csv('payments.csv', index=False)
    services_df.to_csv('services.csv', index=False)
    appointments_df.to_csv('appointments.csv', index=False)
    
    print("Gotowe! Pliki CSV zostały utworzone.")