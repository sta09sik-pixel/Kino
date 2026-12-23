import re
from alembic import op
import sqlalchemy as sa

revision = '0002_norm'
down_revision = '0001_raw'
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table('viewers',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('full_name', sa.String(150), nullable=False),
        sa.Column('phone', sa.String(30), nullable=False),
        sa.Column('email', sa.String(100), nullable=True)
    )
    op.create_table('cinemas',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(100), nullable=False, unique=True)
    )
    op.create_table('halls',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('cinema_id', sa.Integer, sa.ForeignKey('cinemas.id'), nullable=False),
        sa.Column('hall_number', sa.Integer, nullable=False),
        sa.Column('hall_type', sa.String(50), nullable=False)
    )
    op.create_table('movies',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('title', sa.String(200), nullable=False, unique=True),
        sa.Column('age_rating', sa.String(10), nullable=False),
        sa.Column('duration_minutes', sa.Integer, nullable=False)
    )
    op.create_table('genres',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(50), nullable=False, unique=True)
    )
    op.create_table('movie_genres',
        sa.Column('movie_id', sa.Integer, sa.ForeignKey('movies.id'), primary_key=True),
        sa.Column('genre_id', sa.Integer, sa.ForeignKey('genres.id'), primary_key=True)
    )
    op.create_table('sessions',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('movie_id', sa.Integer, sa.ForeignKey('movies.id'), nullable=False),
        sa.Column('hall_id', sa.Integer, sa.ForeignKey('halls.id'), nullable=False),
        sa.Column('start_time', sa.String(30), nullable=False)
    )
    op.create_table('payment_methods',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(50), nullable=False, unique=True)
    )
    op.create_table('orders',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('viewer_id', sa.Integer, sa.ForeignKey('viewers.id'), nullable=False),
        sa.Column('payment_method_id', sa.Integer, sa.ForeignKey('payment_methods.id'), nullable=False),
        sa.Column('purchase_date', sa.String(20), nullable=False)
    )
    op.create_table('tickets',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('order_id', sa.Integer, sa.ForeignKey('orders.id'), nullable=False),
        sa.Column('session_id', sa.Integer, sa.ForeignKey('sessions.id'), nullable=False),
        sa.Column('row_num', sa.Integer, nullable=False),
        sa.Column('seat_num', sa.Integer, nullable=False),
        sa.Column('price', sa.Numeric(10, 2), nullable=False)
    )

    conn = op.get_bind()
    raw_rows = conn.execute(sa.text("SELECT * FROM raw_cinema_data")).fetchall()

    viewers_cache, cinemas_cache, halls_cache = {}, {}, {}
    movies_cache, genres_cache, pay_cache, sessions_cache = {}, {}, {}, {}

    for row in raw_rows:
        contacts = [c.strip() for c in row.viewer_contacts.split(';')]
        phone = contacts[0]
        email = contacts[1] if len(contacts) > 1 else None
        if phone not in viewers_cache:
            res = conn.execute(
                sa.text("INSERT INTO viewers (full_name, phone, email) VALUES (:n, :p, :e)"),
                {'n': row.viewer, 'p': phone, 'e': email}
            )
            viewers_cache[phone] = res.lastrowid
        viewer_id = viewers_cache[phone]

        cinema_name, hall_part = [x.strip() for x in row.cinema_and_hall.split(',')]
        if cinema_name not in cinemas_cache:
            res = conn.execute(sa.text("INSERT INTO cinemas (name) VALUES (:n)"), {'n': cinema_name})
            cinemas_cache[cinema_name] = res.lastrowid
        cinema_id = cinemas_cache[cinema_name]

        hall_match = re.match(r"Зал (\d+) \((.+)\)", hall_part)
        hall_num, hall_type = int(hall_match.group(1)), hall_match.group(2)
        hall_key = (cinema_id, hall_num)
        if hall_key not in halls_cache:
            res = conn.execute(
                sa.text("INSERT INTO halls (cinema_id, hall_number, hall_type) VALUES (:c, :n, :t)"),
                {'c': cinema_id, 'n': hall_num, 't': hall_type}
            )
            halls_cache[hall_key] = res.lastrowid
        hall_id = halls_cache[hall_key]

        movie_match = re.match(r"(.+) \((\d+\+), (\d+) мин\)", row.movie_info)
        title, age, duration = movie_match.group(1), movie_match.group(2), int(movie_match.group(3))
        if title not in movies_cache:
            res = conn.execute(
                sa.text("INSERT INTO movies (title, age_rating, duration_minutes) VALUES (:t, :a, :d)"),
                {'t': title, 'a': age, 'd': duration}
            )
            movies_cache[title] = res.lastrowid
            for g in [x.strip() for x in row.genres.split(';')]:
                if g not in genres_cache:
                    gres = conn.execute(sa.text("INSERT INTO genres (name) VALUES (:n)"), {'n': g})
                    genres_cache[g] = gres.lastrowid
                conn.execute(
                    sa.text("INSERT INTO movie_genres (movie_id, genre_id) VALUES (:m, :g)"),
                    {'m': movies_cache[title], 'g': genres_cache[g]}
                )
        movie_id = movies_cache[title]

        sess_key = (movie_id, hall_id, row.session_time)
        if sess_key not in sessions_cache:
            res = conn.execute(
                sa.text("INSERT INTO sessions (movie_id, hall_id, start_time) VALUES (:m, :h, :s)"),
                {'m': movie_id, 'h': hall_id, 's': row.session_time}
            )
            sessions_cache[sess_key] = res.lastrowid
        session_id = sessions_cache[sess_key]

        if row.payment_method not in pay_cache:
            res = conn.execute(sa.text("INSERT INTO payment_methods (name) VALUES (:n)"), {'n': row.payment_method})
            pay_cache[row.payment_method] = res.lastrowid
        pay_id = pay_cache[row.payment_method]

        conn.execute(
            sa.text("INSERT INTO orders (id, viewer_id, payment_method_id, purchase_date) VALUES (:id, :v, :p, :d)"),
            {'id': row.ticket_order_id, 'v': viewer_id, 'p': pay_id, 'd': row.purchase_date}
        )

        seats_list = [s.strip() for s in row.seats.split(';')]
        prices_list = [float(p.strip()) for p in row.seat_prices.split(';')]
        for seat_str, price in zip(seats_list, prices_list):
            s_match = re.match(r"Ряд (\d+) Место (\d+)", seat_str)
            r_num, s_num = int(s_match.group(1)), int(s_match.group(2))
            conn.execute(
                sa.text("""
                    INSERT INTO tickets (order_id, session_id, row_num, seat_num, price)
                    VALUES (:o, :s, :r, :sn, :pr)
                """),
                {'o': row.ticket_order_id, 's': session_id, 'r': r_num, 'sn': s_num, 'pr': price}
            )

    op.drop_table('raw_cinema_data')

def downgrade() -> None:
    for tbl in ['tickets', 'orders', 'payment_methods', 'sessions', 'movie_genres', 'genres', 'movies', 'halls', 'cinemas', 'viewers']:
        op.drop_table(tbl)
