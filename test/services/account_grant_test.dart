import 'package:flutter_test/flutter_test.dart';
import 'package:word_wizard/services/account_grant.dart';

void main() {
  final now = DateTime.utc(2026, 12, 15);

  test('a premium row with no end date is a grant', () {
    expect(grantIsActive({'premium': true, 'expires_at': null}, now), isTrue);
  });

  test('an expired, non-premium or missing row is not', () {
    expect(grantIsActive({'premium': true, 'expires_at': '2026-12-01T00:00:00Z'}, now), isFalse);
    expect(grantIsActive({'premium': false, 'expires_at': null}, now), isFalse);
    expect(grantIsActive(null, now), isFalse);
  });

  test('a future end date is still a grant', () {
    expect(grantIsActive({'premium': true, 'expires_at': '2027-01-01T00:00:00Z'}, now), isTrue);
  });
}
