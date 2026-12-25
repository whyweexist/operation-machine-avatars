from avatars import leads
from avatars.leads_repository import LeadsRepository
from conftest import token


def test_deleted_config_is_not_overwritten(db):
    old = db['leads'].find_one({'_id': 3})
    result = leads.save_data(db, {'user_id': 'u1', 'project_id': 'p2',
                                  'message_display': 'New'}, token('u1')).json()
    assert result['id'] != '3'
    assert db['leads'].find_one({'_id': 3}) == old
    assert leads.find_lead(db, 'u1', 'p2')['message_display'] == 'New'


def test_repository_excludes_deleted_records(db):
    db['leads'].insert_one({'user_id': 'u1', 'project_id': 'p1', 'kind': 'lead', 'deleted_at': 'yesterday'})
    assert len(LeadsRepository(db).records('u1', 'p1')) == 1


def test_config_round_trip(db):
    saved = leads.save_data(db, {'user_id': 'u1', 'project_id': 'p1', 'message_display': 'New'}, token('u1')).json()
    assert leads.get_data_lead(db, 'u1', 'p1').json() == saved
