"""Check Envarel 3D Lab settings. Only --apply writes to the GitHub API."""
import argparse
import json
import subprocess

REPO = 'repos/envarel/3d-lab'
RULE = {
    'name': 'Keep main history', 'target': 'branch', 'enforcement': 'active',
    'conditions': {'ref_name': {'include': ['refs/heads/main'], 'exclude': []}},
    'rules': [{'type': 'deletion'}, {'type': 'non_fast_forward'}],
    'bypass_actors': [],
}


def api(path='', method='GET', body=None):
    args = ['gh', 'api', '--hostname', 'github.com', '-X', method, REPO+path]
    if body is not None:
        args.extend(['--input', '-'])
    p = subprocess.run(args, input=json.dumps(body) if body is not None else '',
                       text=True, capture_output=True)
    if p.returncode:
        raise RuntimeError(p.stderr.strip().splitlines()[0] if p.stderr else 'API unavailable')
    return json.loads(p.stdout) if p.stdout.strip() else {}


def inventory(path):
    items = api(path+'?per_page=100')
    if len(items) >= 100:
        raise RuntimeError('Review additional pages manually')
    return items


def rules_ok(rule):
    return (all(rule.get(k) == RULE[k] for k in ('conditions','target','enforcement'))
            and not rule.get('bypass_actors')
            and {r['type'] for r in rule['rules']} >= {'non_fast_forward','deletion'})


def run(apply=False):
    repo = api()
    if apply and (not repo['private'] or repo['default_branch'] != 'main'
                  or not repo['permissions'].get('admin')):
        raise SystemExit('Apply requires private main and an admin account.')
    failed = []

    def check(name, operation):
        try:
            if not operation():
                raise RuntimeError('missing or disabled')
            print('PASS', name)
        except RuntimeError as err:
            failed.append(name)
            print('CHECK', name, err)

    def main_rule():
        existing = api('/rulesets?per_page=100')
        matches = [r for r in existing if r['name']==RULE['name']]
        if matches:
            if len(matches)!=1:
                return False
            return rules_ok(api('/rulesets/'+str(matches[0]['id'])))
        if not apply or len(existing)>=100:
            return False
        result = api('/rulesets','POST',RULE)
        return rules_ok(api('/rulesets/'+str(result['id'])))

    def set_and_check(path, method, body, verify):
        if apply:
            api(path, method, body)
        return verify(api(path))

    check('Collaborator-only PRs and open issues', lambda: set_and_check(
        '', 'PATCH', {'pull_request_creation_policy':'collaborators_only','has_issues':True},
        lambda r: r['pull_request_creation_policy']=='collaborators_only' and r['has_issues']))
    check('Private repository on main', lambda: repo.get('private') is True
          and repo.get('default_branch') == 'main')
    check('Main deletion and force-push protection',main_rule)
    check('Effective main protection', lambda: api('/branches/main').get('protected') is True)
    check('No teams with write access', lambda: all(t.get('permission') in ('pull', 'triage')
          for t in inventory('/teams')))
    check('Only expected writer', lambda: [u['login'].lower() for u in
          inventory('/collaborators') if u['permissions']['push']] == ['freesoul1982'])
    check('Read-only Actions default and no PR approval', lambda: set_and_check(
        '/actions/permissions/workflow','PUT',
        {'default_workflow_permissions':'read','can_approve_pull_request_reviews':False},
        lambda r: r.get('default_workflow_permissions')=='read'
        and r.get('can_approve_pull_request_reviews') is False))
    check('Dependabot alerts',lambda: set_and_check('/vulnerability-alerts','PUT',None,lambda r: True))
    features = {'secret_scanning':{'status':'enabled'},
                'secret_scanning_push_protection':{'status':'enabled'}}
    def scanning_enabled(response):
        settings = response.get('security_and_analysis')
        if not settings or not features.keys() <= settings.keys():
            raise RuntimeError('settings unavailable')
        return all(settings[k].get('status') == 'enabled' for k in features)

    check('Secret scanning and push protection',lambda: set_and_check(
        '', 'PATCH', {'security_and_analysis':features},
        scanning_enabled))
    check('Private vulnerability reporting', lambda: set_and_check(
        '/private-vulnerability-reporting','PUT',None,lambda r: r.get('enabled')))
    check('No write deploy keys', lambda: all(k['read_only'] for k in inventory('/keys')))
    return int(bool(failed))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true',help='Apply available protections to private main')
    raise SystemExit(run(parser.parse_args().apply))
