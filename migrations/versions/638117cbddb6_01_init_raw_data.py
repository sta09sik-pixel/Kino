from alembic import op
import sqlalchemy as sa

revision = '0001_raw'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    raw_table = op.create_table(
        'raw_cinema_data',
        sa.Column('ticket_order_id', sa.Integer, primary_key=True),
        sa.Column('purchase_date', sa.String),
        sa.Column('viewer', sa.String),
        sa.Column('viewer_contacts', sa.String),
        sa.Column('cinema_and_hall', sa.String),
        sa.Column('movie_info', sa.String),
        sa.Column('genres', sa.String),
        sa.Column('session_time', sa.String),
        sa.Column('seats', sa.String),
        sa.Column('seat_prices', sa.String),
        sa.Column('payment_method', sa.String),
    )

    op.bulk_insert(raw_table, [
        {
            'ticket_order_id': 501,
            'purchase_date': '15.12.2026',
            'viewer': 'Смирнов Алексей',
            'viewer_contacts': '+7-900-111-2233; alex@mail.ru',
            'cinema_and_hall': 'КиноМир Центр, Зал 1 (IMAX)',
            'movie_info': 'Дюна: Часть вторая (16+, 166 мин)',
            'genres': 'Фантастика; Боевик; Драма',
            'session_time': '15.12.2026 19:00',
            'seats': 'Ряд 5 Место 10; Ряд 5 Место 11',
            'seat_prices': '650; 650',
            'payment_method': 'Карта'
        },
        {
            'ticket_order_id': 502,
            'purchase_date': '15.12.2026',
            'viewer': 'Козлова Мария',
            'viewer_contacts': '+7-900-444-5566',
            'cinema_and_hall': 'КиноМир Юг, Зал 3 (Стандарт)',
            'movie_info': 'Головоломка 2 (6+, 96 мин)',
            'genres': 'Мультфильм; Комедия',
            'session_time': '16.12.2026 14:30',
            'seats': 'Ряд 3 Место 4',
            'seat_prices': '400',
            'payment_method': 'СБП'
        },
        {
            'ticket_order_id': 503,
            'purchase_date': '16.12.2026',
            'viewer': 'Смирнов Алексей',
            'viewer_contacts': '+7-900-111-2233; alex@mail.ru',
            'cinema_and_hall': 'КиноМир Центр, Зал 2 (VIP)',
            'movie_info': 'Оппенгеймер (18+, 180 мин)',
            'genres': 'Биография; Драма; История',
            'session_time': '16.12.2026 21:00',
            'seats': 'Ряд 2 Место 1; Ряд 2 Место 2',
            'seat_prices': '1200; 1200',
            'payment_method': 'Карта'
        },
        {
            'ticket_order_id': 504,
            'purchase_date': '16.12.2026',
            'viewer': 'Волков Дмитрий',
            'viewer_contacts': '+7-900-777-8899; volkov@ya.ru',
            'cinema_and_hall': 'КиноМир Юг, Зал 3 (Стандарт)',
            'movie_info': 'Дюна: Часть вторая (16+, 166 мин)',
            'genres': 'Фантастика; Боевик; Драма',
            'session_time': '17.12.2026 18:15',
            'seats': 'Ряд 7 Место 8',
            'seat_prices': '450',
            'payment_method': 'Наличные'
        }
    ])

def downgrade() -> None:
    op.drop_table('raw_cinema_data')
