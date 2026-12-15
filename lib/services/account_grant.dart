import 'package:supabase_flutter/supabase_flutter.dart' as sb;

/// Premium granted to an account on the server rather than bought in a
/// store: the `entitlements` row the backend already trusts for AI limits.
/// Only the service role can write that table (no user policy), so a grant
/// is set by hand in the dashboard — in practice for store reviewers'
/// accounts while billing isn't live. A purchase still flows through
/// [PurchasesService]; this only ever adds access, never removes it.
abstract class AccountGrantApi {
  /// Whether the signed-in account's row says premium and hasn't expired.
  /// False when signed out or the backend can't be reached.
  Future<bool> premiumGranted();
}

class NoAccountGrantApi implements AccountGrantApi {
  const NoAccountGrantApi();
  @override
  Future<bool> premiumGranted() async => false;
}

class SupabaseAccountGrantApi implements AccountGrantApi {
  final sb.SupabaseClient _client;
  SupabaseAccountGrantApi(this._client);

  @override
  Future<bool> premiumGranted() async {
    final uid = _client.auth.currentUser?.id;
    if (uid == null) return false;
    try {
      final row = await _client
          .from('entitlements')
          .select('premium, expires_at')
          .eq('user_id', uid)
          .maybeSingle();
      return grantIsActive(row, DateTime.now());
    } catch (_) {
      return false;
    }
  }
}

/// The row's verdict: premium, and either no end date or one still ahead.
bool grantIsActive(Map<String, dynamic>? row, DateTime now) {
  if (row == null || row['premium'] != true) return false;
  final expires = row['expires_at'];
  if (expires == null) return true;
  final at = DateTime.tryParse(expires.toString());
  return at != null && at.isAfter(now);
}
