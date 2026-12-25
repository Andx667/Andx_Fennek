[EntityEditorProps(category: "TTT/Fennek", description: "Sight of the weapon station with range setting and laser rangefinder")]
class TTT_FennekSightComponentClass : SCR_2DSightsComponentClass
{
}

//! Sight of the weapon station. The game has no range setting for turrets, so this one tilts the picture against the
//! barrel by the angle the selected weapon needs. Range keys: steps; illumination key: laser rangefinder.
class TTT_FennekSightComponent : SCR_2DSightsComponent
{
	protected const string ACTION_RANGE = "WeaponZeroing";

	[Attribute("", UIWidgets.Auto, desc: "Ranges in metres, rising")]
	protected ref array<float> m_aRanges;

	[Attribute("", UIWidgets.Auto, desc: "Angle between barrel and line of sight for each range, in degrees")]
	protected ref array<float> m_aAngles;

	[Attribute("3000", UIWidgets.EditBox, desc: "Reach of the laser rangefinder in metres")]
	protected float m_fLaserReach;

	protected float m_fRange;
	protected bool m_bMeasured;
	protected float m_fTilt;
	protected TTT_FennekLoaderComponent m_Loader;
	protected bool m_bLoadingShown;
	protected TextWidget m_wRange;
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
			return;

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

		m_fTilt = Math.Lerp(m_fTilt, AngleForRange(m_fRange), Math.Min(1, timeSlice * 8));
		if (!m_Loader)
			m_Loader = TTT_FennekLoaderComponent.Cast(owner.FindComponent(TTT_FennekLoaderComponent));
		if (m_Loader && m_Loader.IsLoading() != m_bLoadingShown)
		{
			m_bLoadingShown = m_Loader.IsLoading();
			ShowRange(m_fRange);
		}

		vector tilt[3], transform[4];
		Math3D.AnglesToMatrix(Vector(0, -m_fTilt, 0), tilt);
		Math3D.MatrixMultiply3(m_aMount, tilt, transform);
		transform[3] = m_aMount[3];
		mount.Set(owner, m_sMountBone, transform);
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
		if (part < 1)
			SetRange(part * m_fLaserReach, true);
		else if (m_wRange)
			m_wRange.SetText("LRF ----");
	}

	//------------------------------------------------------------------------------------------------
	override void OnSightADSActivated()
	{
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
				m_wRange.SetShadow(4, ARGB(200, 0, 0, 0));
			}
		}

		if (m_fRange == 0 && m_aRanges && !m_aRanges.IsEmpty())
			m_fRange = m_aRanges[Math.Min(2, m_aRanges.Count() - 1)];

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
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		Close();
		super.OnDelete(owner);
	}
}
