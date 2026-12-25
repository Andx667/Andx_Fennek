class TTT_FennekCarriedComponentClass : ScriptComponentClass
{
}

//! Something a soldier carries in front of them. While carried, every machine places it locally; when it is put down the server sends the final position.
class TTT_FennekCarriedComponent : ScriptComponent
{
	[RplProp(onRplName: "OnStateChanged")]
	protected RplId m_VehicleId = RplId.Invalid();

	[RplProp(onRplName: "OnStateChanged")]
	protected RplId m_CarrierId = RplId.Invalid();

	[RplProp(onRplName: "OnStateChanged")]
	protected vector m_vPosition;

	[RplProp(onRplName: "OnStateChanged")]
	protected float m_fYaw;

	//------------------------------------------------------------------------------------------------
	//! Server
	void Setup(RplId vehicle, vector position, float yaw)
	{
		m_VehicleId = vehicle;
		Place(position, yaw);
	}

	//------------------------------------------------------------------------------------------------
	static IEntity FromId(RplId id)
	{
		if (!id.IsValid())
			return null;

		RplComponent rpl = RplComponent.Cast(Replication.FindItem(id));
		if (!rpl)
			return null;

		return rpl.GetEntity();
	}

	//------------------------------------------------------------------------------------------------
	static RplId ToId(IEntity entity)
	{
		if (!entity)
			return RplId.Invalid();

		RplComponent rpl = RplComponent.Cast(entity.FindComponent(RplComponent));
		if (!rpl)
			return RplId.Invalid();

		return rpl.Id();
	}

	//------------------------------------------------------------------------------------------------
	IEntity GetCarrier()
	{
		return FromId(m_CarrierId);
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void PickUp(IEntity user)
	{
		if (m_CarrierId.IsValid())
			return;

		m_CarrierId = ToId(user);
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void PutDown()
	{
		m_CarrierId = RplId.Invalid();
		Place(GetOwner().GetOrigin(), GetOwner().GetYawPitchRoll()[0]);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: put the item on the ground below the position
	protected void Place(vector position, float yaw)
	{
		vector before = GetOwner().GetOrigin();
		m_vPosition = Ground(position);
		m_fYaw = yaw;
		Replication.BumpMe();
		OnStateChanged();

		RplComponent rpl = RplComponent.Cast(GetOwner().FindComponent(RplComponent));
		if (rpl)
			rpl.ForceNodeMovement(before);
	}

	//------------------------------------------------------------------------------------------------
	protected void OnStateChanged()
	{
		if (!m_CarrierId.IsValid() && m_vPosition != vector.Zero)
			Move(m_vPosition, m_fYaw);
	}

	//------------------------------------------------------------------------------------------------
	protected void Move(vector position, float yaw)
	{
		vector transform[4];
		Math3D.AnglesToMatrix(Vector(yaw, 0, 0), transform);
		transform[3] = position;
		GetOwner().SetWorldTransform(transform);
		GetOwner().Update();
	}

	//------------------------------------------------------------------------------------------------
	//! Floor or terrain below a point, also inside buildings
	protected vector Ground(vector position)
	{
		TraceParam trace = new TraceParam();
		trace.Start = position + "0 1 0";
		trace.End = position - "0 4 0";
		trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;

		array<IEntity> exclude = {GetOwner()};
		IEntity carrier = GetCarrier();
		if (carrier)
			exclude.Insert(carrier);

		trace.ExcludeArray = exclude;
		float hit = GetOwner().GetWorld().TraceMove(trace, null);
		return trace.Start + (trace.End - trace.Start) * hit;
	}

	//------------------------------------------------------------------------------------------------
	//! Is the item still within reach of its cable?
	bool IsConnected()
	{
		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! Right, up and forward of the carrier's feet
	protected vector GetCarryOffset()
	{
		return "0 0.15 0.9";
	}

	//------------------------------------------------------------------------------------------------
	protected bool MustDrop(IEntity carrier)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(carrier);
		if (!character || character.IsInVehicle())
			return true;

		CharacterControllerComponent controller = character.GetCharacterController();
		return !controller || controller.IsDead() || !IsConnected();
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode())
			SetEventMask(owner, EntityEvent.FRAME);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnFrame(IEntity owner, float timeSlice)
	{
		if (m_CarrierId.IsValid())
		{
			IEntity carrier = GetCarrier();
			if (carrier)
			{
				vector transform[4];
				carrier.GetWorldTransform(transform);
				Move(GetCarryOffset().Multiply4(transform), carrier.GetYawPitchRoll()[0]);
			}

			if (Replication.IsServer() && MustDrop(carrier))
				PutDown();
		}
	}
}
