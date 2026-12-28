[ComponentEditorProps(category: "Andx/Fennek", description: "Moves belt, bolt, barrel, handle and cover of the gun on the weapon station")]
class Andx_FennekGunComponentClass : ScriptComponentClass
{
}

//! Only for the eye: every computer with a picture moves the parts by itself, from the rounds in the gun and the replicated state of Andx_FennekLoaderComponent.
//! All movements are relative to the pose of the model: x right, y up, z towards the muzzle.
class Andx_FennekGunComponent : ScriptComponent
{
	[Attribute("30", UIWidgets.EditBox, desc: "Rounds in the visible belt")]
	protected int m_iRounds;

	[Attribute("0.0145", UIWidgets.EditBox, desc: "Distance of two rounds in the belt")]
	protected float m_fRoundPitch;

	[Attribute("0.03", UIWidgets.EditBox, desc: "Distance of the first round from the start of the belt's path")]
	protected float m_fFirstRound;

	[Attribute("", UIWidgets.EditBox, desc: "Path of the belt in the model: x y z x y z ... The weapon station brings the one it needs")]
	protected string m_sBeltPath;

	[Attribute("0.014", UIWidgets.EditBox, desc: "Way of the whole gun in its cradle with every shot")]
	protected float m_fSlide;

	[Attribute("0", UIWidgets.EditBox, desc: "Way of the barrel with every shot")]
	protected float m_fBarrelTravel;

	[Attribute("0", UIWidgets.EditBox, desc: "Way of the bolt. It waits at the back while there is something to fire")]
	protected float m_fBoltTravel;

	[Attribute("0", UIWidgets.EditBox, desc: "Way of the cocking handle")]
	protected float m_fHandleTravel;

	[Attribute("82", UIWidgets.EditBox, desc: "Degrees the cover opens. 0: the belt is pushed in with the cover closed and the gun is cocked twice, as on the M2")]
	protected float m_fCoverAngle;

	[Attribute("0.045", UIWidgets.EditBox, desc: "Seconds of the movement after a shot")]
	protected float m_fShotTime;

	protected static const float NEAR = 80; // metres, further away nothing moves
	protected static const float TIMELINE = 10; // seconds the tracks below are written for
	protected static const float NEW_BELT = 4.8; // from here on the belt is a full one
	protected static const float PULL = 0.3; // metres the belt goes back into the trough

	// pairs of time and value
	protected static const ref array<float> HANDLE = {0.45, 0, 0.95, 1, 1.15, 1, 1.5, 0};
	protected static const ref array<float> COVER = {2.0, 0, 2.6, 1, 7.6, 1, 8.0, 0};
	protected static const ref array<float> BELT_OUT = {3.1, 0, 3.8, 1, 6.2, 1, 7.2, 0};
	protected static const ref array<float> HANDLE_TWICE = {7.5, 0, 7.9, 1, 8.05, 1, 8.3, 0, 8.6, 0, 9.0, 1, 9.15, 1, 9.4, 0};

	protected float m_fReload = -1; // seconds on the timeline, below 0 nothing is going on
	protected bool m_bWasLoading;
	protected float m_fShot; // 1 right after a shot, runs to 0
	protected int m_iAmmo = -1;
	protected int m_iBelt; // rounds the belt shows: the loader empties the gun as soon as it starts, the old belt has to be taken out first
	protected float m_fBeltGone;
	protected bool m_bSettled;

	protected Andx_FennekLoaderComponent m_Loader;
	protected BaseWeaponComponent m_Weapon;
	protected bool m_bBones;
	protected int m_iGun, m_iCover, m_iHandle, m_iBolt, m_iBarrel;
	protected ref array<vector> m_aPath = {};
	protected float m_fPathLength = 0.005;
	protected ref array<int> m_aBelt = {};
	protected ref array<vector> m_aBeltRest = {}; // place of every round in the model
	protected ref array<float> m_aBeltAngle = {};

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode() && !System.IsConsoleApp())
			GetGame().GetCallqueue().CallLater(Tick, 0, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	protected bool Find(notnull IEntity owner)
	{
		if (!m_Loader && owner.GetParent())
			m_Loader = Andx_FennekLoaderComponent.Cast(owner.GetParent().FindComponent(Andx_FennekLoaderComponent));

		if (!m_Weapon)
			m_Weapon = BaseWeaponComponent.Cast(owner.FindComponent(BaseWeaponComponent));

		return m_Loader && m_Weapon;
	}

	//------------------------------------------------------------------------------------------------
	protected static void ReadPath(string text, notnull array<vector> path)
	{
		array<string> numbers = {};
		text.Split(" ", numbers, true);
		for (int n = 0; n + 2 < numbers.Count(); n += 3)
			path.Insert(Vector(numbers[n].ToFloat(), numbers[n + 1].ToFloat(), numbers[n + 2].ToFloat()));
	}

	//------------------------------------------------------------------------------------------------
	protected bool FindBones(notnull IEntity owner)
	{
		if (m_bBones)
			return true;

		Animation animation = owner.GetAnimation();
		if (!animation || animation.GetBoneIndex("w_gun") == -1)
			return false;

		m_bBones = true;
		m_iGun = animation.GetBoneIndex("w_gun");
		m_iCover = animation.GetBoneIndex("w_cover");
		m_iHandle = animation.GetBoneIndex("w_handle");
		m_iBolt = animation.GetBoneIndex("w_bolt");
		m_iBarrel = animation.GetBoneIndex("w_barrel");

		array<vector> rest = {};
		ReadPath(m_sBeltPath, rest);
		ReadPath(m_Loader.GetBeltPath(), m_aPath);
		if (m_aPath.Count() < 2)
			m_aPath.Copy(rest);

		for (int p = 1; p < m_aPath.Count(); p++)
			m_fPathLength += vector.Distance(m_aPath[p - 1], m_aPath[p]);

		if (rest.Count() < 2)
			return true;

		for (int i = 0; i < m_iRounds; i++)
		{
			string number = i.ToString();
			if (i < 10)
				number = "0" + number;

			m_aBelt.Insert(animation.GetBoneIndex("w_belt_" + number));
			vector place;
			float angle;
			Along(rest, m_fFirstRound + m_fRoundPitch * i, place, angle);
			m_aBeltRest.Insert(place);
			m_aBeltAngle.Insert(angle);
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	protected void Tick(IEntity owner)
	{
		if (!owner || !Find(owner))
			return;

		// the first time from any distance: the belt has to lie in the station it is on
		if ((m_bBones && !IsNear(owner)) || !FindBones(owner))
			return;

		float time = GetGame().GetWorld().GetTimeSlice();
		bool loading = m_Loader.IsLoading();
		if (loading && !m_bWasLoading)
			m_fReload = 0;

		m_bWasLoading = loading;
		CountShots(time);

		if (m_fReload >= 0)
		{
			m_fReload += time * TIMELINE / Math.Max(m_Loader.GetLoadingTime(), 1);
			// interrupted, or done
			if (m_fReload > TIMELINE || (!loading && m_fReload < 8.5))
				m_fReload = -1;

			m_bSettled = false;
		}

		if (m_bSettled)
			return;

		m_bSettled = m_fShot <= 0 && m_fReload < 0;
		Move(owner);
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsNear(notnull IEntity owner)
	{
		vector camera[4];
		GetGame().GetWorld().GetCurrentCamera(camera);
		return vector.DistanceSq(camera[3], owner.GetOrigin()) < NEAR * NEAR;
	}

	//------------------------------------------------------------------------------------------------
	protected void CountShots(float time)
	{
		if (m_fShot > 0)
			m_fShot = Math.Max(0, m_fShot - time / m_fShotTime);

		BaseMagazineComponent magazine = m_Loader.GetGunMagazine();
		int ammo = 0;
		if (magazine)
			ammo = magazine.GetAmmoCount();

		ShowRounds(ammo, time);
		if (ammo == m_iAmmo)
			return;

		if (m_iAmmo > ammo && m_iAmmo - ammo < 5 && m_fReload < 0)
			m_fShot = 1;

		m_iAmmo = ammo;
		m_bSettled = false;
	}

	//------------------------------------------------------------------------------------------------
	//! Many rounds gone at once are a reload about to start or to end: that belt stays until the reload has taken it out
	protected void ShowRounds(int ammo, float time)
	{
		if (m_fReload > NEW_BELT)
			m_iBelt = m_iRounds;

		if (m_fReload >= 0 || ammo == m_iBelt)
		{
			m_fBeltGone = 0;
			return;
		}

		m_fBeltGone += time;
		if (m_iBelt - ammo > 4 && m_fBeltGone < 1.5)
			return;

		m_iBelt = ammo;
		m_fBeltGone = 0;
		m_bSettled = false;
	}

	//------------------------------------------------------------------------------------------------
	protected void Move(notnull IEntity owner)
	{
		float handle, cover, pull;
		if (m_fReload >= 0)
		{
			pull = Track(BELT_OUT, m_fReload);
			if (m_fCoverAngle > 0)
			{
				handle = Track(HANDLE, m_fReload);
				cover = Track(COVER, m_fReload);
			}
			else
			{
				handle = Track(HANDLE_TWICE, m_fReload);
			}
		}

		float bolt = handle;
		if (m_iAmmo > 0 || m_fReload > 0.95)
			bolt = 1;

		if (m_fShot > 0 && m_fReload < 0)
			bolt = Math.AbsFloat(2 * m_fShot - 1);

		PutBone(owner, m_iGun, vector.Zero, Vector(0, 0, -m_fSlide * m_fShot), 1);
		PutBone(owner, m_iHandle, vector.Zero, Vector(0, 0, -m_fHandleTravel * handle), 1);
		PutBone(owner, m_iBolt, vector.Zero, Vector(0, 0, -m_fBoltTravel * bolt), 1);
		PutBone(owner, m_iBarrel, vector.Zero, Vector(0, 0, -m_fBarrelTravel * m_fShot), 1);
		PutBone(owner, m_iCover, Vector(m_fCoverAngle * cover, 0, 0), vector.Zero, 1);

		float back = pull * PULL + m_fShot * m_fRoundPitch;
		foreach (int i, int bone : m_aBelt)
		{
			// what has been fired is gone from the far end, what is pulled out lies at the bottom, out of sight
			float distance = m_fFirstRound + m_fRoundPitch * i + back;
			if (i >= m_iBelt || distance > m_fPathLength)
			{
				PutBone(owner, bone, vector.Zero, vector.Zero, 0.001);
				continue;
			}

			vector place;
			float angle;
			Along(m_aPath, distance, place, angle);
			PutBone(owner, bone, Vector(0, 0, angle - m_aBeltAngle[i]), place - m_aBeltRest[i], 1);
		}
	}

	//------------------------------------------------------------------------------------------------
	//! For the test commands
	string Describe()
	{
		return string.Format("reload %1 shot %2 ammo %3 belt %4 path %5 rounds %6", m_fReload, m_fShot, m_iAmmo, m_iBelt, m_fPathLength, m_aBelt.Count());
	}

	//------------------------------------------------------------------------------------------------
	//! Place and direction (degrees) at a distance from the start of a line
	protected static void Along(notnull array<vector> path, float distance, out vector place, out float angle)
	{
		int last = path.Count() - 2;
		for (int i = 0; i <= last; i++)
		{
			vector step = path[i + 1] - path[i];
			float length = step.Length();
			if (distance <= length || i == last)
			{
				place = path[i] + step * (distance / length);
				angle = Math.Atan2(-step[1], -step[0]) * Math.RAD2DEG;
				return;
			}

			distance -= length;
		}
	}

	//------------------------------------------------------------------------------------------------
	protected static float Track(notnull array<float> track, float t)
	{
		int last = track.Count() - 2;
		if (t <= track[0])
			return track[1];

		for (int i = 0; i < last; i += 2)
		{
			if (t < track[i + 2])
			{
				float x = (t - track[i]) / (track[i + 2] - track[i]);
				return Math.Lerp(track[i + 1], track[i + 3], x * x * (3 - 2 * x));
			}
		}

		return track[last + 1];
	}

	//------------------------------------------------------------------------------------------------
	//! \param turn degrees about x (rear end up), y and z (counterclockwise seen from behind). The game wants radians: yaw, pitch, roll clockwise
	protected void PutBone(notnull IEntity owner, int bone, vector turn, vector shift, float scale)
	{
		if (bone != -1)
			owner.GetAnimation().SetBone(owner, bone, Vector(turn[1], -turn[0], -turn[2]) * Math.DEG2RAD, shift, scale);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Tick);

		super.OnDelete(owner);
	}
}
