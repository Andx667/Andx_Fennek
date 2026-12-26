[EntityEditorProps(category: "Andx/Fennek", description: "Sight of the weapon station with range setting and laser rangefinder")]
class Andx_FennekSightComponentClass : SCR_NV2DSightsComponentClass
{
}

//! Sight of the weapon station and of the sensor head, by day or (with the night materials set) by night. The game has no range setting for turrets, so this one tilts the picture against the
//! barrel by the angle the selected weapon needs. Range keys: steps; illumination key: laser rangefinder.
class Andx_FennekSightComponent : SCR_NV2DSightsComponent
{
	protected const string ACTION_RANGE = "WeaponZeroing";
	protected const string CONTEXT_AIM = "TurretMovementContext";

	[Attribute("", UIWidgets.Auto, desc: "Ranges in metres, rising")]
	protected ref array<float> m_aRanges;

	[Attribute("", UIWidgets.Auto, desc: "Angle between barrel and line of sight for each range, in degrees")]
	protected ref array<float> m_aAngles;

	[Attribute("3000", UIWidgets.EditBox, desc: "Reach of the laser rangefinder in metres")]
	protected float m_fLaserReach;

	[Attribute("0", UIWidgets.CheckBox, desc: "Sensor head: shows direction and target grid, and looks from the tripod while the sensor is deployed")]
	protected bool m_bObserver;

	protected float m_fRange;
	protected string m_sTarget;
	protected string m_sShown;
	protected bool m_bNoSignal;
	protected static IEntity s_LastOwner; // day and night sight of one station share the range
	protected static float s_fLastRange;
	protected bool m_bMeasured;
	protected float m_fTilt;
	protected Andx_FennekLoaderComponent m_Loader;
	protected Andx_FennekSensorComponent m_Sensor;
	protected bool m_bLoadingShown;
	protected TextWidget m_wRange;
	protected Widget m_wDark; // covers the picture without a signal
	protected vector m_aMount[4];
	protected bool m_bMountStored;

	[Attribute("v_turret_gun", desc: "Bone that carries the sight")]
	protected string m_sMountBone;

	//------------------------------------------------------------------------------------------------
	float GetRange()
	{
		return m_fRange;
	}

	//------------------------------------------------------------------------------------------------
	void SetRange(float range, bool measured = false)
	{
		if (!m_aRanges || m_aRanges.IsEmpty())
		{
			m_fRange = range;
			return;
		}

		s_LastOwner = GetOwner();
		s_fLastRange = range;
		m_fRange = Math.Clamp(range, m_aRanges[0], m_aRanges[m_aRanges.Count() - 1]);
		m_bMeasured = measured;
		ShowRange(range);
	}

	//------------------------------------------------------------------------------------------------
	protected void ShowRange(float range)
	{
		if (!m_wRange)
			return;

		string text = Math.Round(m_fRange).ToString() + " m";
		if (m_bMeasured)
			text = "LRF " + Math.Round(range).ToString() + " m";

		if (range > m_fRange + 1)
			text += "  MAX " + Math.Round(m_fRange).ToString() + " m";

		if (m_bLoadingShown)
			text = "LOADING";

		m_wRange.SetText(text);
	}

	//------------------------------------------------------------------------------------------------
	protected float AngleForRange(float range)
	{
		if (!m_aRanges || !m_aAngles || m_aRanges.IsEmpty() || m_aAngles.Count() != m_aRanges.Count())
			return 0;

		for (int i = 1; i < m_aRanges.Count(); i++)
		{
			if (range <= m_aRanges[i])
				return Math.Lerp(m_aAngles[i - 1], m_aAngles[i], (range - m_aRanges[i - 1]) / (m_aRanges[i] - m_aRanges[i - 1]));
		}

		return m_aAngles[m_aAngles.Count() - 1];
	}

	//------------------------------------------------------------------------------------------------
	//! Entity that carries the lens: the station itself or the sensor on its tripod
	protected IEntity FindLens(IEntity owner)
	{
		m_bNoSignal = false;
		if (!m_bObserver)
			return owner;

		if (!m_Sensor && owner.GetRootParent())
			m_Sensor = Andx_FennekSensorComponent.Cast(owner.GetRootParent().FindComponent(Andx_FennekSensorComponent));
		if (!m_Sensor || !m_Sensor.IsDeployed())
			return owner;

		IEntity lens = m_Sensor.GetTripodSensor();
		if (lens)
			return lens;

		m_bNoSignal = true;
		return owner;
	}

	//------------------------------------------------------------------------------------------------
	protected static string Number(float value, int digits)
	{
		int number = value;
		return number.ToString(digits);
	}

	//------------------------------------------------------------------------------------------------
	protected void ShowObserver()
	{
		if (!m_wRange)
			return;

		vector camera[4];
		GetOwner().GetWorld().GetCurrentCamera(camera);
		string text = "NO SIGNAL";
		if (!m_bNoSignal)
			text = "AZ " + Number(Math.Repeat(camera[2].ToYaw() + 0.5, 360), 3);
		if (!m_bNoSignal && m_sTarget != "")
			text += "   " + m_sTarget;

		if (text == m_sShown)
			return;

		m_sShown = text;
		m_wRange.SetText(text);
	}

	//------------------------------------------------------------------------------------------------
	//! The game's vehicle sight camera only follows the mounting point of the sight, so that one is tilted
	protected override void OnSightADSPostFrame(IEntity owner, float timeSlice)
	{
		super.OnSightADSPostFrame(owner, timeSlice);

		PointInfo mount = GetPositionPointInfo();
		if (!mount)
			return;

		if (!m_bMountStored)
		{
			mount.GetLocalTransform(m_aMount);
			m_bMountStored = true;
		}

		if (m_bObserver)
		{
			// the observer's seat is only connected to the optics of the sensor: the game shows the sight to no other connection. Aiming has to be switched on here
			GetGame().GetInputManager().ActivateContext(CONTEXT_AIM);
			ShowObserver();
			if (m_wDark)
				m_wDark.SetVisible(m_bNoSignal);
		}

		m_fTilt = Math.Lerp(m_fTilt, AngleForRange(m_fRange), Math.Min(1, timeSlice * 8));
		if (!m_Loader)
			m_Loader = Andx_FennekLoaderComponent.Cast(owner.FindComponent(Andx_FennekLoaderComponent));
		if (m_Loader && m_Loader.IsLoading() != m_bLoadingShown)
		{
			m_bLoadingShown = m_Loader.IsLoading();
			ShowRange(m_fRange);
		}

		vector tilt[3], transform[4];
		Math3D.AnglesToMatrix(Vector(0, -m_fTilt, 0), tilt);
		Math3D.MatrixMultiply3(m_aMount, tilt, transform);
		transform[3] = m_aMount[3];

		// The camera needs the mounting point on the station itself, so the lens on the tripod is expressed from there
		IEntity lens = FindLens(owner);
		if (lens != owner)
		{
			vector here[4], there[4], world[4];
			BoneTransform(owner, here);
			BoneTransform(lens, there);
			Math3D.MatrixMultiply4(there, transform, world);
			Math3D.MatrixInvMultiply4(here, world, transform);
		}

		mount.Set(owner, m_sMountBone, transform);
	}

	//------------------------------------------------------------------------------------------------
	//! Where the bone with the sight is in the world
	protected void BoneTransform(IEntity entity, out vector transform[4])
	{
		vector world[4], bone[4];
		entity.GetWorldTransform(world);
		Animation animation = entity.GetAnimation();
		if (!animation || !animation.GetBoneMatrix(animation.GetBoneIndex(m_sMountBone), bone))
		{
			transform = world;
			return;
		}

		Math3D.MatrixMultiply4(world, bone, transform);
	}

	//------------------------------------------------------------------------------------------------
	protected void ActionRange(float value, EActionTrigger trigger)
	{
		if (value == 0 || !m_aRanges)
			return;

		int next = -1;
		foreach (int i, float range : m_aRanges)
		{
			if (value > 0 && range > m_fRange + 1)
			{
				next = i;
				break;
			}

			if (value < 0 && range < m_fRange - 1)
				next = i;
		}

		if (next >= 0)
			SetRange(m_aRanges[next]);
	}

	//------------------------------------------------------------------------------------------------
	//! The sight has no lit reticle, its key works the laser
	protected override void ToggleIllumination(float value, EActionTrigger trigger)
	{
		Measure();
	}

	//------------------------------------------------------------------------------------------------
	void Measure()
	{
		if (m_bNoSignal)
			return;

		IEntity owner = GetOwner();
		BaseWorld world = owner.GetWorld();
		vector camera[4];
		world.GetCurrentCamera(camera);

		TraceParam trace = new TraceParam();
		trace.Start = camera[3];
		trace.End = camera[3] + camera[2] * m_fLaserReach;
		trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
		trace.LayerMask = EPhysicsLayerPresets.Projectile;
		trace.Exclude = owner.GetRootParent();
		float part = world.TraceMove(trace, null);
		if (m_bObserver)
		{
			m_sTarget = "LRF ----";
			if (part < 1)
			{
				vector target = camera[3] + camera[2] * m_fLaserReach * part;
				m_fRange = part * m_fLaserReach;
				m_sTarget = "LRF " + Math.Round(m_fRange).ToString() + " m   GRID " + Number(target[0] / 10, 4) + " " + Number(target[2] / 10, 4);
			}
		}
		else if (part < 1)
			SetRange(part * m_fLaserReach, true);
		else if (m_wRange)
			m_wRange.SetText("LRF ----");
	}

	//------------------------------------------------------------------------------------------------
	override void OnSightADSActivated()
	{
		// The round picture always fills the height of the screen, whatever field of view the player has set
		SCR_SightsZoomFOVInfo zoom = SCR_SightsZoomFOVInfo.Cast(GetFOVInfo());
		if (zoom)
		{
			SetFovZoomed(CalculateZoomFOV(zoom.GetBaseZoom()));
			SetObjectiveFov(GetFovZoomed());
		}

		super.OnSightADSActivated();
		GetGame().GetInputManager().AddActionListener(ACTION_RANGE, EActionTrigger.DOWN, ActionRange);

		if (!m_wRange)
		{
			m_wRange = TextWidget.Cast(GetGame().GetWorkspace().CreateWidget(WidgetType.TextWidgetTypeID, WidgetFlags.VISIBLE | WidgetFlags.IGNORE_CURSOR, Color.FromRGBA(170, 255, 150, 255), 10));
			if (m_wRange)
			{
				FrameSlot.SetAnchorMin(m_wRange, 0.5, 0.5);
				FrameSlot.SetAnchorMax(m_wRange, 0.5, 0.5);
				FrameSlot.SetAlignment(m_wRange, 0.5, 0.5);
				FrameSlot.SetPos(m_wRange, 0, 360);
				FrameSlot.SetSizeToContent(m_wRange, true);
				m_wRange.SetExactFontSize(30);
				m_wRange.SetShadow(12, ARGB(255, 0, 0, 0), 1);
			}
		}

		if (m_bObserver && !m_wDark)
		{
			m_wDark = GetGame().GetWorkspace().CreateWidget(WidgetType.ImageWidgetTypeID, WidgetFlags.IGNORE_CURSOR | WidgetFlags.STRETCH | WidgetFlags.BLEND, Color.Black, 9);
			if (m_wDark)
			{
				FrameSlot.SetAnchorMin(m_wDark, 0, 0);
				FrameSlot.SetAnchorMax(m_wDark, 1, 1);
				FrameSlot.SetOffsets(m_wDark, 0, 0, 0, 0);
				m_wDark.SetVisible(false);
			}
		}

		if (m_fRange == 0 && m_aRanges && !m_aRanges.IsEmpty())
			m_fRange = m_aRanges[Math.Min(2, m_aRanges.Count() - 1)];

		if (s_LastOwner == GetOwner())
			m_fRange = s_fLastRange;

		m_sShown = "";
		SetRange(m_fRange, m_bMeasured);
	}

	//------------------------------------------------------------------------------------------------
	override void OnSightADSDeactivated()
	{
		super.OnSightADSDeactivated();
		Close();
	}

	//------------------------------------------------------------------------------------------------
	protected void Close()
	{
		if (GetGame() && GetGame().GetInputManager())
			GetGame().GetInputManager().RemoveActionListener(ACTION_RANGE, EActionTrigger.DOWN, ActionRange);

		if (m_wRange)
			m_wRange.RemoveFromHierarchy();
		m_wRange = null;

		if (m_wDark)
			m_wDark.RemoveFromHierarchy();
		m_wDark = null;
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		Close();
		super.OnDelete(owner);
	}
}
