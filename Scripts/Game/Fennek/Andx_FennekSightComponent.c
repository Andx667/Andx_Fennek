[EntityEditorProps(category: "Andx/Fennek", description: "Sight of the weapon station with range setting and laser rangefinder")]
class Andx_FennekSightComponentClass : SCR_NV2DSightsComponentClass
{
	//------------------------------------------------------------------------------------------------
	ResourceName GetGrainMaterial()
	{
		return m_rScopeGrainMaterial;
	}
}

//! Sight of the weapon station and of the sensor head, by day, by night (with the night materials set) or as a thermal picture (with the thermal material set). The game has no range setting for turrets, so this one tilts the picture against the
//! barrel by the angle the selected weapon needs. Range keys: steps; illumination key: laser rangefinder.
class Andx_FennekSightComponent : SCR_NV2DSightsComponent
{
	protected const string ACTION_RANGE = "WeaponZeroing";
	protected const string CONTEXT_AIM = "TurretMovementContext";
	protected const string CONTEXT_ZOOM = "TurretWeaponMagnificationContext";
	protected const float NEAR_REACH = 150; // up to this distance the lens is turned to where the barrel hits
	protected const float NEAREST = 5;

	// The crew looks at the picture of a camera on a screen: 4:3, with a data line above and below. The game's own layout for sights is a round eyepiece, whose parts are hidden meanwhile
	protected const string LAYOUT_ROOT = "Optic_DefaultLayout";
	protected const string LAYOUT_FRONT = "HFrontObjective";
	protected const string LAYOUT_REAR = "HRearEyePiece";
	protected static const ref array<string> EYEPIECE = {"ImgPaddingLeft", "ImgPaddingRight", "ImgPaddingTop", "ImgPaddingBottom", "ImgVignette", "ImgScratches", "ImgDust", "BlurObjective"};
	protected const float SCREEN_HEIGHT = 0.9; // part of the monitor's height
	protected const float SCREEN_ASPECT = 1.3333;
	protected const float SCREEN_EDGE = 3;
	protected const int TEXT_SIZE = 28;
	protected const int COLOR_PRIORITY = 12;
	protected const int THERMAL_PRIORITY = 11; // free slot in the game's chain of camera effects

	[Attribute("", UIWidgets.Auto, desc: "Ranges in metres, rising")]
	protected ref array<float> m_aRanges;

	[Attribute("", UIWidgets.Auto, desc: "Angle between barrel and line of sight for each range, in degrees")]
	protected ref array<float> m_aAngles;

	[Attribute("0", UIWidgets.EditBox, desc: "How far the lens sits to the right of the barrel in metres")]
	protected float m_fLensRight;

	[Attribute("0", UIWidgets.EditBox, desc: "How far the lens sits below the barrel in metres")]
	protected float m_fLensBelow;

	[Attribute("0", UIWidgets.EditBox, desc: "Speed of the bullet at the muzzle in m/s, 0: no correction for near targets")]
	protected float m_fMuzzleSpeed;

	[Attribute("3000", UIWidgets.EditBox, desc: "Reach of the laser rangefinder in metres")]
	protected float m_fLaserReach;

	[Attribute("TAGSICHT", UIWidgets.EditBox, desc: "Name of station and camera, shown above the picture as on the screen of the console")]
	protected string m_sCamera;

	[Attribute("1", UIWidgets.CheckBox, desc: "The crew looks at a screen. Off: directly through a periscope, with a round picture")]
	protected bool m_bScreen;

	[Attribute("0", UIWidgets.CheckBox, desc: "Night sight that only exists if the vehicle has the option")]
	protected bool m_bOptionalSight;

	[Attribute("0", UIWidgets.CheckBox, desc: "The laser rangefinder only works if the vehicle has the option")]
	protected bool m_bOptionalLaser;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Material that changes the colors, for a black and white camera", params: "emat")]
	protected ResourceName m_sColorMaterial;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Thermal camera: material of the effect", params: "emat")]
	protected ResourceName m_sThermalMaterial;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Periscope: thermal material for the console, whose screen cannot show the view through the glass", params: "emat")]
	protected ResourceName m_sConsoleMaterial;

	[Attribute("", UIWidgets.EditBox, desc: "Periscope: name of the camera on the console")]
	protected string m_sConsoleCamera;

	[Attribute("0", UIWidgets.CheckBox, desc: "Sensor head: shows direction and target grid, and looks from the tripod while the sensor is deployed")]
	protected bool m_bObserver;

	protected float m_fRange;
	protected string m_sTarget;
	protected string m_sShown;
	protected bool m_bNoSignal;
	protected static IEntity s_LastOwner; // all sights of one station share the range
	protected static float s_fLastRange;
	protected static bool s_bLastMeasured;
	protected static IEntity s_ZoomOwner; // and the zoom
	protected static int s_iLastZoom;
	protected bool m_bMeasured;
	protected float m_fTilt;
	protected float m_fYaw;
	protected Andx_FennekLoaderComponent m_Loader;
	protected Andx_FennekSensorComponent m_Sensor;
	protected bool m_bLoadingShown;
	protected Widget m_wScreen; // frame around the picture, holds the widgets below
	protected TextWidget m_wCamera;
	protected TextWidget m_wZoom;
	protected TextWidget m_wRange;
	protected Widget m_wDark; // covers the picture without a signal
	protected float m_fShownZoom;
	protected static Andx_FennekSightComponent s_ScreenUser; // all sights use the same layout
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
		s_bLastMeasured = measured;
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
	//! Angles from the barrel to the line of sight that meets the bullet at this distance: left and down positive, in degrees
	protected void AnglesForDistance(float distance, out float left, out float down)
	{
		left = 0;
		down = AngleForRange(distance);
		if (m_fMuzzleSpeed <= 0 || !m_aRanges || m_aRanges.IsEmpty())
			return;

		distance = Math.Max(distance, NEAREST);
		left = Math.Atan2(m_fLensRight, distance) * Math.RAD2DEG;
		if (distance >= m_aRanges[0])
			return;

		// nearer than the table: drop without air resistance
		float time = distance / m_fMuzzleSpeed;
		down = Math.Atan2(4.905 * time * time - m_fLensBelow, distance) * Math.RAD2DEG;
	}

	//------------------------------------------------------------------------------------------------
	//! \return distance to what the lens sees with these angles, NEAR_REACH if there is nothing nearer
	protected float LookDistance(IEntity owner, notnull TraceParam trace, vector mount[4], float left, float down)
	{
		vector turn[3], view[3];
		Math3D.AnglesToMatrix(Vector(-left, -down, 0), turn);
		Math3D.MatrixMultiply3(mount, turn, view);
		trace.End = trace.Start + view[2] * NEAR_REACH;
		return owner.GetWorld().TraceMove(trace, null) * NEAR_REACH;
	}

	//------------------------------------------------------------------------------------------------
	//! The lens sits beside and below the barrel. On near targets the shots would land next to the crosshair, so the distance there is measured all the time.
	//! Only depends on where the barrel points, not on where the camera looks at the moment: otherwise the picture would swing at edges
	protected float AimDistance(IEntity owner)
	{
		if (m_fMuzzleSpeed <= 0 || m_bObserver)
			return m_fRange;

		vector bone[4], lens[4];
		BoneTransform(owner, bone);
		Math3D.MatrixMultiply4(bone, m_aMount, lens);

		TraceParam trace = new TraceParam();
		trace.Start = lens[3];
		trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
		trace.LayerMask = EPhysicsLayerPresets.Projectile;
		trace.Exclude = owner.GetRootParent();

		float left, down;
		float distance = m_fRange;
		for (int i = 0; i < 3; i++)
		{
			AnglesForDistance(distance, left, down);
			float seen = LookDistance(owner, trace, lens, left, down);
			if (seen >= Math.Min(NEAR_REACH, m_fRange))
				break;

			distance = seen;
		}

		return distance;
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

		// the game only listens to the zoom keys for its own turret controllers
		if (m_SightsFovInfo && m_SightsFovInfo.GetStepsCount() > 1)
			GetGame().GetInputManager().ActivateContext(CONTEXT_ZOOM);

		if (m_wZoom && m_SightsFovInfo && m_fShownZoom != m_SightsFovInfo.GetCurrentZoom())
		{
			m_fShownZoom = m_SightsFovInfo.GetCurrentZoom();
			m_wZoom.SetText(Math.Round(m_fShownZoom).ToString() + "x");
		}

		float left, down;
		AnglesForDistance(AimDistance(owner), left, down);
		float speed = Math.Min(1, timeSlice * 8);
		m_fTilt = Math.Lerp(m_fTilt, down, speed);
		m_fYaw = Math.Lerp(m_fYaw, left, speed);
		if (!m_Loader)
			m_Loader = Andx_FennekLoaderComponent.Cast(owner.FindComponent(Andx_FennekLoaderComponent));
		if (m_Loader && m_Loader.IsLoading() != m_bLoadingShown)
		{
			m_bLoadingShown = m_Loader.IsLoading();
			ShowRange(m_fRange);
		}

		vector tilt[3], transform[4];
		Math3D.AnglesToMatrix(Vector(-m_fYaw, -m_fTilt, 0), tilt);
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
		if (m_bNoSignal || !HasLaser())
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
	protected override void UpdateCameraMaterials(bool useDefaultMaterials)
	{
		super.UpdateCameraMaterials(useDefaultMaterials);

		SetEffect(THERMAL_PRIORITY, PostProcessEffectType.ThermalImaging, m_sThermalMaterial, !useDefaultMaterials);
		SetEffect(COLOR_PRIORITY, PostProcessEffectType.Colors, m_sColorMaterial, !useDefaultMaterials);
	}

	//------------------------------------------------------------------------------------------------
	protected void SetEffect(int priority, PostProcessEffectType type, ResourceName material, bool on)
	{
		BaseWorld world = GetOwner().GetWorld();
		if (material.IsEmpty() || !world)
			return;

		if (!on)
			material = "";

		world.SetCameraPostProcessEffect(world.GetCurrentCameraId(), priority, type, material);
	}

	//------------------------------------------------------------------------------------------------
	//! \return selected sight of the station or the sensor the soldier operates, null if there is none
	static Andx_FennekSightComponent FindUsed(IEntity soldier)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(soldier);
		if (!character || !character.GetCompartmentAccessComponent())
			return null;

		BaseCompartmentSlot seat = character.GetCompartmentAccessComponent().GetCompartment();
		if (!seat)
			return null;

		TurretControllerComponent controller = TurretControllerComponent.Cast(seat.GetController());
		if (!controller)
			controller = seat.GetAttachedTurret();
		if (!controller || !controller.GetTurretComponent())
			return null;

		return Andx_FennekSightComponent.Cast(controller.GetTurretComponent().GetSights());
	}

	//------------------------------------------------------------------------------------------------
	//! Has the soldier just switched to a sight the vehicle does not have?
	static bool IsMissing(IEntity soldier)
	{
		Andx_FennekSightComponent sight = FindUsed(soldier);
		if (!sight || !sight.m_bOptionalSight)
			return false;

		Andx_FennekOptionsComponent options = Andx_FennekOptionsComponent.Find(sight.GetOwner());
		return !options || !options.HasNightVision();
	}

	//------------------------------------------------------------------------------------------------
	// For the picture on the console, see Andx_FennekConsoleScreenComponent
	bool IsObserver()
	{
		return m_bObserver;
	}

	//------------------------------------------------------------------------------------------------
	string GetCameraName()
	{
		if (!m_sConsoleCamera.IsEmpty())
			return m_sConsoleCamera;

		return m_sCamera;
	}

	//------------------------------------------------------------------------------------------------
	protected ResourceName GetConsoleThermal()
	{
		if (!m_sConsoleMaterial.IsEmpty())
			return m_sConsoleMaterial;

		return m_sThermalMaterial;
	}

	//------------------------------------------------------------------------------------------------
	//! Every night sight is an option of the vehicle
	bool IsNightSight()
	{
		return m_bOptionalSight;
	}

	//------------------------------------------------------------------------------------------------
	bool IsThermalOnConsole()
	{
		return !GetConsoleThermal().IsEmpty();
	}

	//------------------------------------------------------------------------------------------------
	//! Gives the camera of the console the effects of this sight: thermal, black and white or night sight. Those of the sight before are removed
	void SetConsoleEffects(BaseWorld world, int camera, ResourceName night)
	{
		// exposure like the game's own camera, only the thermal picture is paler with it
		ResourceName exposure = SCR_NV2DSightsComponentClass.DEFAULT_HDR_EFFECT_MATERIAL;
		if (IsThermalOnConsole())
			exposure = "";
		else if (m_bOptionalSight)
			exposure = night; // the material of the sight overexposes the small picture

		ResourceName grain;
		Andx_FennekSightComponentClass data = Andx_FennekSightComponentClass.Cast(GetComponentData(GetOwner()));
		if (data)
			grain = data.GetGrainMaterial();

		world.SetCameraPostProcessEffect(camera, THERMAL_PRIORITY, PostProcessEffectType.ThermalImaging, GetConsoleThermal());
		world.SetCameraPostProcessEffect(camera, COLOR_PRIORITY, PostProcessEffectType.Colors, m_sColorMaterial);
		world.SetCameraPostProcessEffect(camera, SCR_NV2DSightsComponentClass.HDR_PRIORITY, PostProcessEffectType.HDR, exposure);
		world.SetCameraPostProcessEffect(camera, SCR_NV2DSightsComponentClass.FILM_GRAIN_PRIORITY, PostProcessEffectType.FilmGrain, grain);
	}

	//------------------------------------------------------------------------------------------------
	//! \return entity that carries the lens, on the mast or on the tripod
	IEntity GetLens()
	{
		return FindLens(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	string GetLensBone()
	{
		return m_sMountBone;
	}

	//------------------------------------------------------------------------------------------------
	bool HasSignal()
	{
		return !m_bNoSignal;
	}

	//------------------------------------------------------------------------------------------------
	//! Place of the lens on its bone, tilted for the range that is set
	void GetLensMount(out vector mount[4])
	{
		vector straight[4], tilt[3];
		if (m_bMountStored)
			straight = m_aMount;
		else if (GetPositionPointInfo())
			GetPositionPointInfo().GetLocalTransform(straight);
		else
			Math3D.MatrixIdentity4(straight);

		float left, down;
		AnglesForDistance(GetSelectedRange(), left, down);
		Math3D.AnglesToMatrix(Vector(-left, -down, 0), tilt);
		Math3D.MatrixMultiply3(straight, tilt, mount);
		mount[3] = straight[3];
	}

	//------------------------------------------------------------------------------------------------
	//! Range that is set, also while nobody looks through the sight. A new station begins with the third step
	float GetSelectedRange()
	{
		if (!m_aRanges || m_aRanges.IsEmpty())
			return 0;

		if (s_LastOwner == GetOwner())
			return Math.Clamp(s_fLastRange, m_aRanges[0], m_aRanges[m_aRanges.Count() - 1]);

		if (m_fRange > 0)
			return m_fRange;

		return m_aRanges[Math.Min(2, m_aRanges.Count() - 1)];
	}

	//------------------------------------------------------------------------------------------------
	//! Zoom that is set, also while nobody looks through the sight
	float GetSelectedZoom()
	{
		SCR_SightsZoomFOVInfo info = SCR_SightsZoomFOVInfo.Cast(GetFOVInfo());
		if (!info)
			return 1;

		array<float> zooms = info.ZoomsToArray();
		if (s_ZoomOwner == GetOwner() && zooms.IsIndexValid(s_iLastZoom))
			return zooms[s_iLastZoom];

		// not the base zoom: that is 1 until somebody has looked through the sight
		return zooms[0];
	}

	//------------------------------------------------------------------------------------------------
	//! Vertical field of view of the picture on the screen, which does not fill the height of the monitor
	float GetPictureFov()
	{
		return 2 * Math.RAD2DEG * Math.Atan2(Math.Tan(CalculateZoomFOV(GetSelectedZoom()) * 0.5 * Math.DEG2RAD) * SCREEN_HEIGHT, 1);
	}

	//------------------------------------------------------------------------------------------------
	protected bool HasLaser()
	{
		if (!m_bOptionalLaser)
			return true;

		Andx_FennekOptionsComponent options = Andx_FennekOptionsComponent.Find(GetOwner());
		return options && options.HasRangefinder1530();
	}

	//------------------------------------------------------------------------------------------------
	//! One step up (1) or down (-1), as the keys do
	void StepZoom(float direction)
	{
		AdjustZoom(direction);
	}

	//------------------------------------------------------------------------------------------------
	//! All cameras of a station have the same steps and keep the one that is set
	protected override void SelectZoomLevel(int id)
	{
		super.SelectZoomLevel(id);
		if (!m_SightsFovInfo)
			return;

		// the game counts one step too far at the end
		m_iSelectedZoomLevel = Math.ClampInt(id, 0, m_SightsFovInfo.GetStepsCount() - 1);
		s_ZoomOwner = GetOwner();
		s_iLastZoom = m_iSelectedZoomLevel;
	}

	//------------------------------------------------------------------------------------------------
	//! Hides or shows the round eyepiece of the game's layout for sights. The opacity of all these parts is 1 there
	protected static void ShowEyepiece(Widget root, bool show)
	{
		float opacity = 0;
		if (show)
			opacity = 1;

		Widget rear = root.FindAnyWidget(LAYOUT_REAR);
		if (rear)
			rear.SetOpacity(opacity);

		Widget front = root.FindAnyWidget(LAYOUT_FRONT);
		if (!front)
			return;

		foreach (string name : EYEPIECE)
		{
			Widget part = front.FindAnyWidget(name);
			if (part)
				part.SetOpacity(opacity);
		}
	}

	//------------------------------------------------------------------------------------------------
	protected Widget Area(float left, float top, float right, float bottom, vector offsetMin, vector offsetMax, Color color, int sort)
	{
		Widget area = GetGame().GetWorkspace().CreateWidget(WidgetType.ImageWidgetTypeID, WidgetFlags.VISIBLE | WidgetFlags.IGNORE_CURSOR | WidgetFlags.STRETCH | WidgetFlags.BLEND, color, sort, m_wScreen);
		if (!area)
			return null;

		FrameSlot.SetAnchorMin(area, left, top);
		FrameSlot.SetAnchorMax(area, right, bottom);
		FrameSlot.SetOffsets(area, offsetMin[0], offsetMin[1], offsetMax[0], offsetMax[1]);
		return area;
	}

	//------------------------------------------------------------------------------------------------
	//! Covers everything outside a rectangle in the middle, measured from the centre
	protected void Surround(float x, float y, Color color, int sort)
	{
		Area(0, 0, 0.5, 1, "0 0 0", Vector(x, 0, 0), color, sort);
		Area(0.5, 0, 1, 1, Vector(x, 0, 0), "0 0 0", color, sort);
		Area(0, 0, 1, 0.5, "0 0 0", Vector(0, y, 0), color, sort);
		Area(0, 0.5, 1, 1, Vector(0, y, 0), "0 0 0", color, sort);
	}

	//------------------------------------------------------------------------------------------------
	//! Text at a distance from the centre. align: 0 begins there, 1 ends there
	protected TextWidget Line(float x, float y, float align)
	{
		TextWidget line = TextWidget.Cast(GetGame().GetWorkspace().CreateWidget(WidgetType.TextWidgetTypeID, WidgetFlags.VISIBLE | WidgetFlags.IGNORE_CURSOR, Color.FromRGBA(170, 255, 150, 255), 14, m_wScreen));
		if (!line)
			return null;

		FrameSlot.SetAnchor(line, 0.5, 0.5);
		FrameSlot.SetAlignment(line, align, 0.5);
		FrameSlot.SetPos(line, x, y);
		FrameSlot.SetSizeToContent(line, true);
		line.SetExactFontSize(TEXT_SIZE);
		return line;
	}

	//------------------------------------------------------------------------------------------------
	protected void OpenScreen()
	{
		if (m_wScreen)
			return;

		WorkspaceWidget workspace = GetGame().GetWorkspace();
		Widget root = workspace.FindAnyWidget(LAYOUT_ROOT);
		if (!root)
			return;

		m_wScreen = workspace.CreateWidget(WidgetType.FrameWidgetTypeID, WidgetFlags.VISIBLE | WidgetFlags.IGNORE_CURSOR, Color.White, 10, root);
		if (!m_wScreen)
			return;

		FrameSlot.SetAnchorMin(m_wScreen, 0, 0);
		FrameSlot.SetAnchorMax(m_wScreen, 1, 1);
		FrameSlot.SetOffsets(m_wScreen, 0, 0, 0, 0);

		float height = workspace.DPIUnscale(workspace.GetHeight());
		if (!m_bScreen)
		{
			// the round picture of the periscope, only the range is shown in it
			m_wRange = Line(0, height * 0.34, 0.5);
			if (m_wRange)
				m_wRange.SetShadow(12, ARGB(255, 0, 0, 0), 1);
			return;
		}

		ShowEyepiece(root, false);
		s_ScreenUser = this;

		float y = height * SCREEN_HEIGHT * 0.5;
		float x = y * SCREEN_ASPECT;
		float line = (y + height * 0.5) * 0.5; // middle of the strip above and below the picture

		if (m_bObserver)
		{
			m_wDark = Area(0, 0, 1, 1, "0 0 0", "0 0 0", Color.Black, 11);
			if (m_wDark)
				m_wDark.SetVisible(false);
		}

		Surround(x, y, Color.FromRGBA(70, 74, 70, 255), 12);
		Surround(x + SCREEN_EDGE, y + SCREEN_EDGE, Color.Black, 13);

		m_wCamera = Line(-x, -line, 0);
		if (m_wCamera)
			m_wCamera.SetText(m_sCamera);

		m_wZoom = Line(x, -line, 1);
		m_fShownZoom = 0;
		m_wRange = Line(0, line, 0.5);
	}

	//------------------------------------------------------------------------------------------------
	override void OnSightADSActivated()
	{
		// The picture always fills the height of the screen, whatever field of view the player has set
		SCR_SightsZoomFOVInfo zoom = SCR_SightsZoomFOVInfo.Cast(GetFOVInfo());
		if (zoom)
		{
			SetFovZoomed(CalculateZoomFOV(zoom.GetBaseZoom()));
			SetObjectiveFov(GetFovZoomed());
		}

		if (s_ZoomOwner == GetOwner())
			m_iSelectedZoomLevel = s_iLastZoom;

		super.OnSightADSActivated();
		GetGame().GetInputManager().AddActionListener(ACTION_RANGE, EActionTrigger.DOWN, ActionRange);

		OpenScreen();

		if (m_fRange == 0 && m_aRanges && !m_aRanges.IsEmpty())
			m_fRange = m_aRanges[Math.Min(2, m_aRanges.Count() - 1)];

		if (s_LastOwner == GetOwner())
		{
			m_fRange = s_fLastRange;
			m_bMeasured = s_bLastMeasured;
		}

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

		if (m_wScreen)
			m_wScreen.RemoveFromHierarchy();
		m_wScreen = null;
		m_wCamera = null;
		m_wZoom = null;
		m_wRange = null;
		m_wDark = null;

		if (s_ScreenUser != this)
			return;

		// other sights use the same layout: give the eyepiece back
		s_ScreenUser = null;
		if (!GetGame() || !GetGame().GetWorkspace())
			return;

		Widget root = GetGame().GetWorkspace().FindAnyWidget(LAYOUT_ROOT);
		if (root)
			ShowEyepiece(root, true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (s_ScreenUser == this)
			UpdateCameraMaterials(true); // the vehicle vanished while the player looked through it

		Close();
		super.OnDelete(owner);
	}
}
