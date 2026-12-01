import pytest

from main.utils.custom_api_errors import ForbiddenProject
from task.models import Project
from api.tests.utils.common import get_url

@pytest.mark.django_db
class TestProjectCreate:

    create_url = get_url('api:groups-projects-list')

    def test_create_project(
            self,
            user,
            group,
            auth_api_client
    ):
        assert not Project.objects.filter(
            owner=user, 
            group=group, 
            title='Test Title', 
            description='Test description'
        ).exists()
        
        test_data = {
            'group': group.id,
            'title': 'Test Title',
            'description': 'Test description'
        }

        response = auth_api_client.post(self.create_url, data=test_data, format='json')

        assert response.status_code == 201, response.data
        assert Project.objects.filter(
            group=group, 
            title='Test Title', 
            description='Test description'
        ).exists()


    def test_no_owner(
            self,
            users,
            auth_client_for,
            group,
    ):
        user = users.create()

        assert group.owner_id != user.id
        test_data = {
            'group': group.id,
            'title': 'Test title',
            'description': 'Description'
        }

        api_client = auth_client_for(user)
        response = api_client.post(self.create_url, data=test_data, format='json')

        assert response.status_code == 403, response.data

    @pytest.mark.parametrize('exclude_field, status', [
        pytest.param('group', 404), 
        pytest.param('title', 400), 
    ])
    def test_not_valid_data(
            self, 
            user,
            group,
            auth_api_client,
            project_data,
            exclude_field,
            status
    ):
        test_data = project_data(exclude_field)
        response = auth_api_client.post(self.create_url, data=test_data, format='json')

        assert response.status_code == status


    def test_not_authenticate(
            self,
            api_client,
            project_data
    ):
        test_data = project_data(None)
        response = api_client.post(self.create_url, data=test_data, format='json')

        assert response.status_code == 401


@pytest.mark.django_db
class TestGetProjects:
    list_url = get_url('api:groups-projects-list')

    @pytest.mark.parametrize('projects_count,', [0, 3, 5, 10])
    def test_get_projects(
            self, 
            auth_api_client,
            user,
            group,
            projects,
            projects_count
    ):
        projects.create_batch(projects_count, owner=user, group=group)

        response = auth_api_client.get(self.list_url)

        assert response.status_code == 200, response.data
        data = response.data['results'][0]['projects']

        assert len(data) == projects_count, data


    @pytest.mark.parametrize('user_type, projects_count, status, expected_count', [
        pytest.param('owner', 2, 200, 2),
        pytest.param('owner', 0, 200, 0),
        pytest.param('ungroup_user', 2, 200, 0),
        pytest.param('ungroup_user', 0, 200, 0)
    ])
    def test_get_projects(
        self,
        projects,
        auth_client_for,
        users,
        user_type, projects_count, status, expected_count
    ):
        new_user = users.create()
        is_owner = True if user_type == 'owner' else False

        projects(projects_count, new_user, is_owner)

        new_client = auth_client_for(new_user)

        response = new_client.get(self.list_url)

        assert response.status_code == status

        if user_type == 'owner':
            data = response.data['results'][0]['projects']

            assert len(data) == expected_count
        else:
            data = response.data['results']

            assert len(data) == expected_count


    def test_anon_user(
            self,
            api_client
    ):
        response = api_client.get(self.list_url)

        assert response.status_code == 401


@pytest.mark.django_db
class TestGetGroupProjects:
    get_url = staticmethod(
        lambda pk: get_url('api:groups-projects-get-group-projects', pk=pk)
    )


    @pytest.mark.parametrize('count, user_type', [
        pytest.param(0, 'owner'),
        pytest.param(5, 'owner'),
        pytest.param(0, 'member'),
        pytest.param(5, 'member')
    ])
    def test_get_project(
            self,
            user,
            users,
            auth_client_for,
            projects,
            user_type,
            count
    ):
        use_user = user if user_type == 'owner' else users.create()

        if user_type == 'owner':
            projects, group = projects(count)
        else:
            projects, group = projects(count, member=use_user)

        response = auth_client_for(use_user).get(self.get_url(group.id))

        assert response.status_code == 200
        data = response.data['results']

        assert len(data) == count, response.data

    @pytest.mark.parametrize('count,', [0, 3, 5])
    def test_not_member(
            self,
            users,
            auth_client_for,
            projects,
            count
    ):
        no_member = users.create()

        _, group =projects(count)

        response = auth_client_for(no_member).get(self.get_url(group.id))

        assert response.status_code == 404


    def test_anon_user(
            self,
            api_client,
            group
    ):
        response = api_client.get(self.get_url(group.id))

        assert response.status_code == 401


@pytest.mark.django_db
class TestGetProject:
    get_url = staticmethod(
        lambda pk: get_url('api:groups-projects-detail', pk=pk)
    )


    @pytest.mark.parametrize('user_type,', ['owner', 'member', 'no_member'])
    def test_get_project(
        self,
        user,
        users,
        auth_client_for,
        custom_project,
        group_with_member,
        user_type
    ):
        users_map = {
            'owner': user,
            'member': users.create(),
            'no_member': users.create()
        }

        
        api_client = auth_client_for(user)
        user = users_map[user_type]
        group = group_with_member((user,)) if user_type != 'owner' else group_with_member()
        project = custom_project(group)

        response = api_client.get(self.get_url(project.id))

        match (user_type):
            case 'owner':
                assert response.status_code == 200
                data = response.data['results']
                assert project.id == data['id']
                assert project.owner == user
            case 'member':
                assert response.status_code == 200
                data = response.data['results']
                assert user.id in [m.id for m in group.members.all()]
            case 'no_members':
                assert response.status_code == 404